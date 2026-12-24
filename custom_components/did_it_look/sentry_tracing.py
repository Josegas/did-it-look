"""Send what the Home Assistant agent does to Sentry Agent Tracing.

Home Assistant's default local model answers through the `ollama` library, which Sentry
does not instrument on its own, so the three kinds of spans are created here:

  invoke_agent   one per question            -> question()
  chat           one per call to the model   -> ollama.AsyncClient.chat
  execute_tool   one per tool call           -> APIInstance.async_call_tool

For the libraries that Sentry knows (OpenAI, Anthropic and Google) it makes the chat span itself.
Home Assistant itself is not modified.
"""
import contextlib
import contextvars
import functools
import importlib
import json
import time

# Home Assistant must be imported before sentry_sdk. The other way around fails with
# "RuntimeError: httpcore was already imported".
from homeassistant.helpers import llm

import sentry_sdk

AGENT = "Home Assistant"
KNOWN = (("openai", "OpenAIIntegration"), ("anthropic", "AnthropicIntegration"),
         ("google_genai", "GoogleGenAIIntegration"))
_question = contextvars.ContextVar("did_it_look_question", default=None)  # the span of the current question
_send_text = True  # the questions, the answers and what the tools return


def setup(dsn, send_text=True, **options):
    """Start Sentry and wrap the model and tool calls.

    Without send_text, Sentry gets the steps, the times, the tokens and the verdict, but no words.
    """
    global _send_text
    _send_text = send_text
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=1.0,
        default_integrations=False,        # only the agent: no logs and no errors of the house
        auto_enabling_integrations=False,
        integrations=list(_known_libraries()),
        data_collection={"gen_ai": {"inputs": send_text, "outputs": send_text}},
        server_name="home",                # do not send the name of the computer
        **options,
    )
    with contextlib.suppress(ImportError):
        import ollama
        if not hasattr(ollama.AsyncClient.chat, "__wrapped__"):
            ollama.AsyncClient.chat = _traced_chat(ollama.AsyncClient.chat)
    if not hasattr(llm.APIInstance.async_call_tool, "traced"):
        llm.APIInstance.async_call_tool = _traced_tool(llm.APIInstance.async_call_tool)
        llm.APIInstance.async_call_tool.traced = True


def _known_libraries():
    for name, integration in KNOWN:
        with contextlib.suppress(ImportError, sentry_sdk.integrations.DidNotEnable):  # not installed in this house
            yield getattr(importlib.import_module(f"sentry_sdk.integrations.{name}"), integration)()


def _words(attributes):
    """Keep what people say at home and what the house answers only if the owner allows it."""
    return attributes if _send_text else {}


@contextlib.contextmanager
def question(text, conversation_id, **facts):
    """Trace one question. Every span inside shares the conversation id."""
    with sentry_sdk.new_scope() as scope:
        sentry_sdk.new_trace()  # parent_span=None alone would reuse the previous trace
        scope.set_attribute("gen_ai.conversation.id", conversation_id)
        with sentry_sdk.start_span(
            name=f"invoke_agent {AGENT}",
            parent_span=None,
            attributes=_common("invoke_agent") | facts | _words({
                "gen_ai.input.messages": json.dumps([_text("user", text)])}),
        ) as span:
            token = _question.set(span)
            try:
                yield span
            finally:
                _question.reset(token)


def answer(span, text, **facts):
    """Add the final answer and our own checks to a question."""
    span.set_attributes(facts | _words({"gen_ai.output.messages": json.dumps([_text("assistant", text)])}))


def _common(operation):
    return {"sentry.op": f"gen_ai.{operation}", "gen_ai.operation.name": operation, "gen_ai.agent.name": AGENT}


def _text(role, text):
    return {"role": role, "parts": [{"type": "text", "content": text}]}


def _fail(span, err):
    span.status = "error"
    span.set_attributes({"error.type": type(err).__name__} | _words({"sentry.status.message": repr(err)}))


def _to_sentry(messages):
    """Convert Ollama messages. Ollama has no call ids, so calls and results are paired in order."""
    system, out, waiting, count = [], [], [], 0
    for m in messages:
        if m.role == "system":
            system.append(m.content or "")
            continue
        if m.role == "tool":
            call_id, name = waiting.pop(0) if waiting else ("unknown", "unknown")
            out.append({"role": "tool", "parts": [
                {"type": "tool_call_response", "id": call_id, "name": name, "content": m.content}]})
            continue
        parts = [{"type": "text", "content": m.content}] if m.content else []
        for call in m.tool_calls or ():
            count += 1
            waiting.append((f"call_{count}", call.function.name))
            parts.append(_call(f"call_{count}", call))
        out.append({"role": m.role, "parts": parts})
    return "\n".join(system), out


def _call(call_id, call):
    return {"type": "tool_call", "id": call_id, "name": call.function.name,
            "arguments": dict(call.function.arguments)}


def _traced_chat(original):
    @functools.wraps(original)
    async def chat(self, *args, **kwargs):
        model = kwargs["model"]
        system, messages = _to_sentry(kwargs.get("messages") or ())
        # active=False: tools start while the model is still streaming, and they
        # must hang from the question, not from this call.
        span = sentry_sdk.start_span(name=f"chat {model}", active=False, attributes=_common("chat") | {
            "gen_ai.provider.name": "ollama",
            "gen_ai.request.model": model,
            "gen_ai.response.model": model,
            "gen_ai.response.streaming": bool(kwargs.get("stream")),
        } | _words({
            "gen_ai.system_instructions": system,
            "gen_ai.input.messages": json.dumps(messages),
            "gen_ai.tool.definitions": json.dumps(kwargs.get("tools") or [], default=str),
        }))
        started = time.monotonic()
        try:
            result = await original(self, *args, **kwargs)
        except BaseException as err:
            _fail(span, err)
            span.end()
            raise
        if kwargs.get("stream"):
            return _watch(span, result, started)
        _finish_chat(span, [result])
        span.end()
        return result
    return chat


async def _watch(span, stream, started):
    """Pass the stream through and close the span when the model is done."""
    chunks = []
    try:
        async for chunk in stream:
            if not chunks:
                span.set_attribute("gen_ai.response.time_to_first_chunk", time.monotonic() - started)
            chunks.append(chunk)
            if chunk.done:  # the last piece brings the token counts
                _finish_chat(span, chunks)
            yield chunk
    except Exception as err:
        _fail(span, err)
        raise
    finally:
        span.end()


def _finish_chat(span, chunks):
    last = chunks[-1]
    text = "".join(c.message.content or "" for c in chunks)
    calls = [call for c in chunks for call in c.message.tool_calls or ()]
    parts = [{"type": "text", "content": text}] if text else []
    parts += [_call(f"new_{i}", call) for i, call in enumerate(calls, 1)]
    tokens_in, tokens_out = last.prompt_eval_count or 0, last.eval_count or 0
    span.set_attributes({
        "gen_ai.response.model": last.model or "unknown",
        "gen_ai.response.finish_reasons": json.dumps(["tool_calls" if calls else last.done_reason]),
        "gen_ai.usage.input_tokens": tokens_in,
        "gen_ai.usage.output_tokens": tokens_out,
        "gen_ai.usage.total_tokens": tokens_in + tokens_out,
    } | _words({"gen_ai.output.messages": json.dumps([{"role": "assistant", "parts": parts}])}))


def _traced_tool(original):
    @functools.wraps(original)
    async def async_call_tool(self, tool_input):
        # The model may still be streaming, and the tool must hang from the question, not from that call.
        parent = {"parent_span": _question.get()} if _question.get() else {}
        with sentry_sdk.start_span(name=f"execute_tool {tool_input.tool_name}", attributes=_common("execute_tool") | {
            "gen_ai.tool.name": tool_input.tool_name,
        } | _words({"gen_ai.tool.call.arguments": json.dumps(tool_input.tool_args, default=str)}), **parent) as span:
            try:
                result = await original(self, tool_input)
            except Exception as err:
                _fail(span, err)
                raise
            if result.error:
                span.status = "error"
            span.set_attributes(_words({"gen_ai.tool.call.result": json.dumps(
                {"data": result.data, "error": result.error}, default=str)}))
            return result
    return async_call_tool
