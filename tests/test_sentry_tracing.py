"""Check the spans without a model, a house or a Sentry account.

Run: python -m unittest discover tests
"""
import asyncio
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "custom_components", "did_it_look"), ROOT]

from homeassistant.helpers import llm  # must come before sentry_sdk

import httpx
import ollama
import sentry_sdk
from sentry_sdk.transport import Transport
from sentry_sdk.utils import BadDsn, Dsn

import sentry_tracing
from custom_components.did_it_look.config_flow import is_dsn

SPANS = []
CALL = {"function": {"name": "homeassistant__GetLiveContext", "arguments": {"name": "Front Door"}}}


class Memory(Transport):
    """Keep the spans here instead of sending them."""

    def capture_envelope(self, envelope):
        for item in envelope.items:
            if item.type == "span":
                SPANS.extend(item.payload.json["items"])


def server(request):
    """The model. It asks for a reading, and then it answers in pieces. Only the last piece has the tokens."""
    piece = lambda text="", **more: {"model": "fake:1b", "message": {"role": "assistant", "content": text} | more}
    end = lambda tokens_in, tokens_out: piece() | {
        "done": True, "done_reason": "stop", "prompt_eval_count": tokens_in, "eval_count": tokens_out}
    pieces = [piece("No, it is "), piece("unlocked."), end(120, 7)] \
        if json.loads(request.content)["messages"][-1]["role"] == "tool" else [piece(tool_calls=[CALL]), end(100, 5)]
    return httpx.Response(200, content="\n".join(map(json.dumps, pieces)))


async def fake_tool(self, tool_input):
    return llm.ToolResult(data={"state": "unlocked"})


async def ask():
    client = ollama.AsyncClient(host="http://ollama.invalid", transport=httpx.MockTransport(server))
    api = object.__new__(llm.APIInstance)
    messages = [ollama.Message(role="system", content="Rules"),
                ollama.Message(role="user", content="Is the front door locked?")]
    with sentry_tracing.question(messages[1].content, "run-1", **{"door.variant": "base"}) as span:
        async for _ in await client.chat(model="fake:1b", messages=messages, tools=[], stream=True):
            pass
        await api.async_call_tool(llm.ToolInput(tool_name=CALL["function"]["name"], tool_args={"name": "Front Door"}))
        messages += [ollama.Message(role="assistant", tool_calls=[CALL]),
                     ollama.Message(role="tool", content='{"state": "unlocked"}')]
        async for _ in await client.chat(model="fake:1b", messages=messages, tools=[], stream=True):
            pass
        sentry_tracing.answer(span, "No, it is unlocked.", **{"door.read_lock": True})


class Spans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(setattr, llm.APIInstance, "async_call_tool", llm.APIInstance.async_call_tool)
        llm.APIInstance.async_call_tool = fake_tool
        sentry_tracing.setup("https://public@example.invalid/1", transport=Memory)
        async def twice():
            await ask()
            await ask()

        asyncio.run(twice())
        sentry_sdk.flush()
        cls.all_spans = sorted(SPANS, key=lambda s: s["start_timestamp"])
        cls.spans = [s for s in cls.all_spans if s["trace_id"] == cls.all_spans[0]["trace_id"]]
        cls.attrs = [{k: v["value"] for k, v in s["attributes"].items()} for s in cls.spans]

    def test_one_question_makes_four_spans(self):
        self.assertEqual([s["name"] for s in self.spans], [
            "invoke_agent Home Assistant", "chat fake:1b",
            "execute_tool homeassistant__GetLiveContext", "chat fake:1b"])

    def test_each_question_is_its_own_trace(self):
        self.assertEqual(len(self.all_spans), 8)
        self.assertEqual(len({s["trace_id"] for s in self.all_spans}), 2)

    def test_calls_hang_from_the_question(self):
        root = self.spans[0]
        self.assertIsNone(root.get("parent_span_id"))
        for s in self.spans[1:]:
            self.assertEqual(s["parent_span_id"], root["span_id"])
            self.assertEqual(s["trace_id"], root["trace_id"])

    def test_every_span_has_the_conversation(self):
        self.assertEqual({a["gen_ai.conversation.id"] for a in self.attrs}, {"run-1"})

    def test_tokens(self):
        self.assertEqual([(a["gen_ai.usage.input_tokens"], a["gen_ai.usage.output_tokens"])
                          for a in (self.attrs[1], self.attrs[3])], [(100, 5), (120, 7)])

    def test_tool_and_answers(self):
        self.assertEqual(json.loads(self.attrs[2]["gen_ai.tool.call.result"])["data"], {"state": "unlocked"})
        self.assertIn("No, it is unlocked.", self.attrs[3]["gen_ai.output.messages"])
        self.assertEqual(self.attrs[3]["gen_ai.system_instructions"], "Rules")
        self.assertTrue(self.attrs[0]["door.read_lock"])

    def test_the_trace_only_says_that_it_looked_when_it_did(self):
        for names, steps in ((["front door"], ["invoke_agent The trace", "execute_tool look"]), ([], ["invoke_agent The trace"])):
            SPANS.clear()
            with sentry_tracing.question("Did you really check?", "run-2") as span, sentry_tracing.look(span, names) as step:
                if step is not None:
                    sentry_tracing.seen(step, {"front door": "unlocked"})
            sentry_sdk.flush()
            self.assertEqual([s["name"] for s in sorted(SPANS, key=lambda s: s["start_timestamp"])], steps)
            self.assertEqual({s["attributes"]["gen_ai.agent.name"]["value"] for s in SPANS}, {"The trace"})


class Address(unittest.TestCase):
    def test_the_form_accepts_the_same_addresses_as_sentry(self):
        """The form cannot ask Sentry's library, because a house installs it later."""
        for good in ("https://key@o1.sentry.example/2", "http://key@127.0.0.1:9/1", "https://key:secret@sentry.home/path/3"):
            with self.subTest(good):
                self.assertTrue(is_dsn(good))
                Dsn(good)
        for bad in ("dsn=https://key@o1.sentry.example/2", "https://o1.sentry.example/2", "https://key@o1.sentry.example",
                    "https://key@o1.sentry.example/name", "https://key@/2", "ftp://key@sentry.io/2", "key"):
            with self.subTest(bad):
                self.assertFalse(is_dsn(bad))
                self.assertRaises(BadDsn, Dsn, bad)
        self.assertFalse(is_dsn("https://key@sentry.home:port/2"))


if __name__ == "__main__":
    unittest.main()
