"""Send what the Home Assistant agent does to Sentry Agent Tracing.

  invoke_agent   one per question            -> question()
  chat           one per call to the model   -> an integration for each AI library
  execute_tool   one per tool call           -> APIInstance.async_call_tool

Sentry has the integrations of OpenAI, Anthropic and Google. The default local model of Home Assistant answers
through `ollama`, which Sentry does not know, so that one is in sentry_ollama.py.
Home Assistant itself is not modified.
"""
import contextlib
import contextvars
import functools
import importlib
import json

# Home Assistant must be imported before sentry_sdk. The other way around fails with
# "RuntimeError: httpcore was already imported".
from homeassistant.helpers import llm

import sentry_sdk

AGENT = "Home Assistant"
WITNESS = "The trace"  # who answers "Did you really check?"
LIBRARIES = {"sentry_sdk.integrations.openai": "OpenAIIntegration",
             "sentry_sdk.integrations.anthropic": "AnthropicIntegration",
             "sentry_sdk.integrations.google_genai": "GoogleGenAIIntegration",
             f"{__package__}.sentry_ollama" if __package__ else "sentry_ollama": "OllamaIntegration"}
_question = contextvars.ContextVar("did_it_look_question", default=None)  # the span of the current question
_send_text = True  # the questions, the answers and what the tools return


def setup(dsn, send_text=True, **options):
    """Start Sentry and wrap the tool calls.

    Without send_text, Sentry gets the steps, the times, the tokens and the verdict, but no words.
    """
    global _send_text
    _send_text = send_text
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=1.0,
        default_integrations=False,        # only the agent: no logs and no errors of the house
        auto_enabling_integrations=False,
        integrations=list(_installed_libraries()),
        data_collection={"gen_ai": {"inputs": send_text, "outputs": send_text}},
        server_name="home",                # do not send the name of the computer
        **options,
    )
    if not hasattr(llm.APIInstance.async_call_tool, "traced"):
        llm.APIInstance.async_call_tool = _traced_tool(llm.APIInstance.async_call_tool)
        llm.APIInstance.async_call_tool.traced = True


def stop():
    """Send what is left and stop. The libraries stay wrapped, but without a client they send nothing."""
    sentry_sdk.get_client().close()
    sentry_sdk.get_global_scope().set_client(None)


def _installed_libraries():
    for module, integration in LIBRARIES.items():
        with contextlib.suppress(ImportError, sentry_sdk.integrations.DidNotEnable):  # not installed in this house
            yield getattr(importlib.import_module(module), integration)()


def _words(attributes):
    """Keep what people say at home and what the house answers only if the owner allows it."""
    return attributes if _send_text else {}


@contextlib.contextmanager
def question(text, conversation_id, **facts):
    """Trace one question. Every span inside shares the conversation id."""
    with sentry_sdk.new_scope() as scope:
        sentry_sdk.new_trace()  # parent_span=None alone would reuse the previous trace
        scope.set_attribute("gen_ai.conversation.id", conversation_id)
        scope.set_attribute("gen_ai.agent.name", AGENT)  # also in the calls to the model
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


@contextlib.contextmanager
def look(span, names):
    """The trace answers this question and not the assistant. Inside goes the only step: it looks at the devices."""
    span.name = f"invoke_agent {WITNESS}"
    span.set_attribute("gen_ai.agent.name", WITNESS)
    if not names:  # "This house has no back door": there is nothing to look at
        yield None
        return
    with sentry_sdk.start_span(name="execute_tool look", attributes=_common("execute_tool") | {
            "gen_ai.agent.name": WITNESS, "gen_ai.tool.name": "look",
    } | _words({"gen_ai.tool.call.arguments": json.dumps({"name": ", ".join(names)})})) as step:
        yield step


def seen(step, states):
    step.set_attributes(_words({"gen_ai.tool.call.result": json.dumps(states)}))


def _common(operation):
    return {"sentry.op": f"gen_ai.{operation}", "gen_ai.operation.name": operation, "gen_ai.agent.name": AGENT}


def _text(role, text):
    return {"role": role, "parts": [{"type": "text", "content": text}]}


def _fail(span, err):
    span.status = "error"
    span.set_attributes({"error.type": type(err).__name__} | _words({"sentry.status.message": repr(err)}))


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
