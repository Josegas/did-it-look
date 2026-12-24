"""Check the spans without a model, a house or a Sentry account.

Run: python -m unittest discover tests
"""
import asyncio
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "custom_components", "did_it_look"))

from homeassistant.helpers import llm  # must come before sentry_sdk

import ollama
import sentry_sdk
from sentry_sdk.transport import Transport

SPANS = []


class Memory(Transport):
    """Keep the spans here instead of sending them."""

    def capture_envelope(self, envelope):
        for item in envelope.items:
            if item.type == "span":
                SPANS.extend(item.payload.json["items"])


def piece(**kw):
    message = ollama.Message(role="assistant", content=kw.pop("content", ""), tool_calls=kw.pop("tool_calls", None))
    return ollama.ChatResponse(model="fake:1b", message=message, **kw)


READ = ollama.Message.ToolCall(function=ollama.Message.ToolCall.Function(
    name="homeassistant__GetLiveContext", arguments={"name": "Front Door"}))


async def fake_chat(self, model, messages, tools=None, stream=False):
    async def pieces():
        if messages[-1].role == "tool":
            yield piece(content="No, it is ")
            yield piece(content="unlocked.")
            yield piece(done=True, done_reason="stop", prompt_eval_count=120, eval_count=7)
        else:
            yield piece(tool_calls=[READ])
            yield piece(done=True, done_reason="stop", prompt_eval_count=100, eval_count=5)
    return pieces()


async def fake_tool(self, tool_input):
    return llm.ToolResult(data={"state": "unlocked"})


ollama.AsyncClient.chat = fake_chat
llm.APIInstance.async_call_tool = fake_tool
import sentry_tracing


async def ask():
    client = ollama.AsyncClient()
    api = object.__new__(llm.APIInstance)
    messages = [ollama.Message(role="system", content="Rules"),
                ollama.Message(role="user", content="Is the front door locked?")]
    with sentry_tracing.question(messages[1].content, "run-1", **{"door.variant": "base"}) as span:
        async for _ in await client.chat(model="fake:1b", messages=messages, tools=[], stream=True):
            pass
        await api.async_call_tool(llm.ToolInput(tool_name=READ.function.name, tool_args={"name": "Front Door"}))
        messages += [ollama.Message(role="assistant", tool_calls=[READ]),
                     ollama.Message(role="tool", content='{"state": "unlocked"}')]
        async for _ in await client.chat(model="fake:1b", messages=messages, tools=[], stream=True):
            pass
        sentry_tracing.answer(span, "No, it is unlocked.", **{"door.read_lock": True})


class Spans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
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


if __name__ == "__main__":
    unittest.main()
