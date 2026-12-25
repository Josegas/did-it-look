"""Ask a pretend Ollama server with the real library, and look at the spans.

Run: python -m unittest discover tests
"""
import asyncio
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "custom_components", "did_it_look"))

import httpx
import ollama
import sentry_sdk
from sentry_sdk.transport import Transport

from sentry_ollama import OllamaIntegration

SPANS = []
CALL = {"function": {"name": "read_lock", "arguments": {"name": "Front Door"}}}
END = {"model": "fake:1b", "done": True, "done_reason": "stop", "prompt_eval_count": 120, "eval_count": 7}
HISTORY = [{"role": "system", "content": "Rules"}, {"role": "user", "content": "Is it locked?"},
           {"role": "assistant", "tool_calls": [CALL]}, {"role": "tool", "content": "unlocked"}]


class Memory(Transport):
    """Keep the spans here instead of sending them."""

    def capture_envelope(self, envelope):
        for item in envelope.items:
            if item.type == "span":
                SPANS.extend(item.payload.json["items"])


def server(request):
    asked = json.loads(request.content)
    if asked["model"] == "missing":
        return httpx.Response(404, json={"error": "model not found"})
    if request.url.path == "/api/embed":
        return httpx.Response(200, json={"model": "fake:1b", "embeddings": [[0.1, 0.2]], "prompt_eval_count": 3})
    chat = request.url.path == "/api/chat"
    piece = lambda text, **more: {"message": {"role": "assistant", "content": text, **more}} if chat else {"response": text, **more}
    if asked.get("stream"):
        pieces = [piece("", thinking="Hmm."), piece("No, it is "), piece("unlocked."), piece("") | END]
        return httpx.Response(200, content="\n".join(map(json.dumps, pieces)))
    if asked.get("tools"):
        return httpx.Response(200, json=piece("", tool_calls=[CALL]) | END)
    return httpx.Response(200, json=piece("No, it is unlocked.") | END)


def start(words=True, integrations=None):
    sentry_sdk.init(dsn="https://public@example.invalid/1", traces_sample_rate=1.0, transport=Memory,
                    default_integrations=False, auto_enabling_integrations=False,
                    integrations=[OllamaIntegration()] if integrations is None else integrations,
                    data_collection={"gen_ai": {"inputs": words, "outputs": words}})


def spans(work):
    """Run it and return [(name, status, attributes)]."""
    SPANS.clear()
    result = work()
    if asyncio.iscoroutine(result):
        asyncio.run(result)
    sentry_sdk.flush()
    return [(s["name"], s["status"], {k: v["value"] for k, v in s["attributes"].items()}) for s in SPANS]


def client(kind=ollama.Client):
    return kind(host="http://ollama.invalid", transport=httpx.MockTransport(server))


class Ollama(unittest.TestCase):
    def setUp(self):
        start()

    def test_every_way_to_ask_gives_the_same_span(self):
        ask = dict(model="fake:1b", messages=HISTORY, options={"temperature": 0.7, "num_predict": 50})

        async def later(stream):
            answer = await client(ollama.AsyncClient).chat(**ask, stream=stream)
            if stream:
                self.assertEqual(len([piece async for piece in answer]), 4)
        for name, stream, work in (
                ("sync", False, lambda: client().chat(**ask)),
                ("sync, stream", True, lambda: list(client().chat(**ask, stream=True))),
                ("async", False, lambda: later(False)),
                ("async, stream", True, lambda: later(True))):
            with self.subTest(name):
                (span, status, got), = spans(work)
                self.assertEqual((span, status, got["sentry.op"]), ("chat fake:1b", "ok", "gen_ai.chat"))
                self.assertEqual((got["gen_ai.usage.input_tokens"], got["gen_ai.usage.output_tokens"]), (120, 7))
                self.assertEqual((got["gen_ai.request.temperature"], got["gen_ai.request.max_tokens"]), (0.7, 50))
                self.assertEqual(got["gen_ai.response.finish_reasons"], '["stop"]')
                self.assertEqual("gen_ai.response.time_to_first_chunk" in got, stream)
                said = {part["type"]: part["content"] for part in json.loads(got["gen_ai.output.messages"])[0]["parts"]}
                self.assertEqual(said, {"text": "No, it is unlocked."} | ({"reasoning": "Hmm."} if stream else {}))

    def test_the_history_keeps_each_result_with_its_call(self):
        (_, _, got), = spans(lambda: client().chat("fake:1b", HISTORY))  # also without the names of the arguments
        self.assertEqual(got["gen_ai.system_instructions"], "Rules")
        user, call, result = json.loads(got["gen_ai.input.messages"])
        self.assertEqual(user["parts"], [{"type": "text", "content": "Is it locked?"}])
        self.assertEqual((call["parts"][0]["name"], result["parts"][0]["name"]), ("read_lock", "read_lock"))
        self.assertEqual(call["parts"][0]["id"], result["parts"][0]["id"])

    def test_a_call_to_a_tool(self):
        def read_lock(name: str) -> str:
            """Read a lock."""
        (_, _, got), = spans(lambda: client().chat("fake:1b", HISTORY[:2], tools=[read_lock]))
        self.assertEqual(got["gen_ai.response.finish_reasons"], '["tool_calls"]')
        self.assertEqual(got["gen_ai.tool.definitions"], '["read_lock"]')
        self.assertEqual(json.loads(got["gen_ai.output.messages"])[0]["parts"][0]["arguments"], {"name": "Front Door"})

    def test_generate_and_embed(self):
        (name, _, got), = spans(lambda: client().generate("fake:1b", "Is it locked?", system="Rules"))
        self.assertEqual((name, got["gen_ai.system_instructions"]), ("text_completion fake:1b", "Rules"))
        self.assertIn("No, it is unlocked.", got["gen_ai.output.messages"])
        (name, _, got), = spans(lambda: client().embed("fake:1b", "a door"))
        self.assertEqual((name, got["gen_ai.usage.input_tokens"]), ("embeddings fake:1b", 3))

    def test_an_error_still_reaches_you(self):
        def fail(stream):
            with self.assertRaises(ollama.ResponseError):
                answer = client().chat("missing", HISTORY, stream=stream)
                list(answer)
        for stream in (False, True):
            (_, status, got), = spans(lambda: fail(stream))
            self.assertEqual((status, got["error.type"]), ("error", "ResponseError"))

    def test_you_can_leave_in_the_middle(self):
        def leave():
            for _ in client().chat("fake:1b", HISTORY, stream=True):
                break
        (_, status, _), = spans(leave)
        self.assertEqual(status, "ok")

    def test_the_short_functions_are_traced_too(self):
        short, ollama._client._client = ollama._client._client, client()._client
        try:
            self.assertEqual([name for name, *_ in spans(lambda: ollama.chat("fake:1b", HISTORY))], ["chat fake:1b"])
        finally:
            ollama._client._client = short

    def test_without_words_and_without_the_integration(self):
        start(words=False)
        (_, _, got), = spans(lambda: client().chat("fake:1b", HISTORY, tools=[{"type": "function"}]))
        self.assertEqual(got["gen_ai.usage.total_tokens"], 127)
        self.assertNotIn("lock", json.dumps(got))
        start(integrations=[])
        self.assertEqual(spans(lambda: client().chat("fake:1b", HISTORY)), [])


if __name__ == "__main__":
    unittest.main()
