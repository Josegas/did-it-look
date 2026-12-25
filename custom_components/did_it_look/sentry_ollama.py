"""Sentry Agent Tracing for Ollama, in one file.

Sentry has no integration for the `ollama` library, so its calls are missing from a trace. This one adds them:

    import sentry_sdk
    from sentry_ollama import OllamaIntegration

    sentry_sdk.init(dsn="...", traces_sample_rate=1.0, integrations=[OllamaIntegration()])

Every call to chat, generate and embed becomes a span with the model, the tokens, the time until the first piece and
the reason why it stopped. It works with Client and AsyncClient, and with or without stream. As in Sentry's own
integrations, `data_collection` decides if the words are sent too.

It needs sentry-sdk 3 and nothing from Home Assistant, so you can copy this file to another project. Start Sentry
before `from ollama import chat`, or that name keeps the function without tracing.
"""
import functools
import inspect
import json
import time

import sentry_sdk
from sentry_sdk.integrations import DidNotEnable, Integration
from sentry_sdk.utils import capture_internal_exceptions

try:
    import ollama
except ImportError:
    raise DidNotEnable("ollama is not installed")

OPERATIONS = {"chat": "chat", "generate": "text_completion", "embed": "embeddings"}  # what Sentry calls each method
OPTIONS = {"temperature": "temperature", "top_p": "top_p", "top_k": "top_k", "seed": "seed", "num_predict": "max_tokens",
           "frequency_penalty": "frequency_penalty", "presence_penalty": "presence_penalty"}


class OllamaIntegration(Integration):
    identifier = "ollama"
    origin = f"auto.ai.{identifier}"

    @staticmethod
    def setup_once():
        for method, operation in OPERATIONS.items():
            setattr(ollama.Client, method, _traced(getattr(ollama.Client, method), operation))
            setattr(ollama.AsyncClient, method, _traced_async(getattr(ollama.AsyncClient, method), operation))
            if isinstance(getattr(ollama, "_client", None), ollama.Client):  # the one behind ollama.chat()
                setattr(ollama, method, getattr(ollama._client, method))


def _traced(method, operation):
    @functools.wraps(method)
    def call_the_model(self, *args, **kwargs):
        call = _start(method, operation, self, args, kwargs)
        if not call:
            return method(self, *args, **kwargs)
        with call:
            result = method(self, *args, **kwargs)
            if not call.stream:
                call.pieces.append(result)
        return call.watch(result) if call.stream else result
    return call_the_model


def _traced_async(method, operation):
    @functools.wraps(method)
    async def call_the_model(self, *args, **kwargs):
        call = _start(method, operation, self, args, kwargs)
        if not call:
            return await method(self, *args, **kwargs)
        with call:
            result = await method(self, *args, **kwargs)
            if not call.stream:
                call.pieces.append(result)
        return call.watch_async(result) if call.stream else result
    return call_the_model


def _start(method, operation, client, args, kwargs):
    sentry = sentry_sdk.get_client()
    if sentry.get_integration(OllamaIntegration) is None:
        return None
    with capture_internal_exceptions():  # a mistake here must never stop the call to the model
        sent = inspect.signature(method).bind(client, *args, **kwargs).arguments
        return _Call(operation, sent, sentry.options["data_collection"]["gen_ai"])


class _Call:
    """One call to the model and its span. With stream, the span ends with the last piece."""

    def __init__(self, operation, sent, words):
        self.stream, self.words, self.pieces, self.started = bool(sent.get("stream")), words, [], time.monotonic()
        self.answering = not self.stream
        options = dict(sent.get("options") or {})
        attributes = {
            "sentry.op": f"gen_ai.{operation}",
            "sentry.origin": OllamaIntegration.origin,
            "gen_ai.operation.name": operation,
            "gen_ai.provider.name": "ollama",
            "gen_ai.request.model": sent.get("model") or "unknown",
            "gen_ai.response.streaming": self.stream,
        } | {f"gen_ai.request.{name}": options[key] for key, name in OPTIONS.items() if options.get(key) is not None}
        if words["inputs"]:
            attributes |= _input(sent)
        # active=False: with stream, a tool can start before the model ends. It must hang from the agent, not from here.
        self.span = sentry_sdk.start_span(
            name=f"{operation} {attributes['gen_ai.request.model']}", active=False, attributes=attributes)

    def __enter__(self):
        return self

    def __exit__(self, kind, err, _):
        if err is None and not self.answering:
            return  # the stream is open, but nobody has asked for its first piece
        with capture_internal_exceptions():
            if err is not None and kind is not GeneratorExit:  # that one only says that nobody wants more pieces
                self.span.status = "error"
                self.span.set_attribute("error.type", kind.__name__)
            if self.pieces:
                self.span.set_attributes(_output(self.pieces, self.words["outputs"]))
        self.span.end()

    def keep(self, piece):
        if not self.pieces:
            self.span.set_attribute("gen_ai.response.time_to_first_chunk", time.monotonic() - self.started)
        self.pieces.append(piece)
        return piece

    def watch(self, stream):
        self.answering = True
        with self:
            for piece in stream:
                yield self.keep(piece)

    async def watch_async(self, stream):
        self.answering = True
        with self:
            async for piece in stream:
                yield self.keep(piece)


def _input(sent):
    if "input" in sent:  # embed
        return {"gen_ai.embeddings.input": json.dumps(sent["input"])}
    messages = [m if isinstance(m, ollama.Message) else ollama.Message(**m) for m in sent.get("messages") or ()]
    if "prompt" in sent:  # generate
        messages = [ollama.Message(role="user", content=sent["prompt"], images=sent.get("images"))]
    system = [m.content or "" for m in messages if m.role == "system"] or [sent.get("system")]
    attributes = {"gen_ai.input.messages": json.dumps(_to_sentry(m for m in messages if m.role != "system"))}
    if any(system):
        attributes["gen_ai.system_instructions"] = "\n".join(system)
    if sent.get("tools"):
        attributes["gen_ai.tool.definitions"] = json.dumps(list(sent["tools"]), default=_describe)
    return attributes


def _describe(tool):
    """A tool can be a dictionary, an object of ollama or a Python function."""
    return tool.model_dump(exclude_none=True) if hasattr(tool, "model_dump") else getattr(tool, "__name__", str(tool))


def _to_sentry(messages):
    """Ollama has no ids for the calls, so calls and results are paired in order."""
    out, waiting, count = [], [], 0
    for m in messages:
        if m.role == "tool":
            call_id, name = waiting.pop(0) if waiting else ("unknown", m.tool_name or "unknown")
            out.append({"role": "tool", "parts": [
                {"type": "tool_call_response", "id": call_id, "name": name, "content": m.content}]})
            continue
        parts = [{"type": "text", "content": m.content}] if m.content else []
        parts += [{"type": "blob", "modality": "image", "content": "[Filtered]"} for _ in m.images or ()]
        for call in m.tool_calls or ():
            count += 1
            waiting.append((f"call_{count}", call.function.name))
            parts.append(_call(f"call_{count}", call))
        out.append({"role": m.role, "parts": parts})
    return out


def _call(call_id, call):
    return {"type": "tool_call", "id": call_id, "name": call.function.name, "arguments": dict(call.function.arguments)}


def _output(pieces, words):
    """Join the pieces. The last one brings the tokens."""
    last, messages = pieces[-1], [p.message for p in pieces if hasattr(p, "message")]
    calls = [call for m in messages for call in m.tool_calls or ()]
    tokens_in, tokens_out = last.prompt_eval_count or 0, last.eval_count or 0
    attributes = {
        "gen_ai.response.model": last.model or "unknown",
        "gen_ai.usage.input_tokens": tokens_in,
        "gen_ai.usage.output_tokens": tokens_out,
        "gen_ai.usage.total_tokens": tokens_in + tokens_out,
    }
    if reason := "tool_calls" if calls else last.done_reason:
        attributes["gen_ai.response.finish_reasons"] = json.dumps([reason])
    if words and not hasattr(last, "embeddings"):
        thinking = "".join((m.thinking or "") for m in messages or pieces)
        text = "".join((m.content or "") for m in messages) or "".join(getattr(p, "response", None) or "" for p in pieces)
        parts = [{"type": "reasoning", "content": thinking}] if thinking else []
        parts += [{"type": "text", "content": text}] if text else []
        parts += [_call(f"new_{i}", call) for i, call in enumerate(calls, 1)]
        attributes["gen_ai.output.messages"] = json.dumps([{"role": "assistant", "parts": parts}])
    return attributes
