"""Run: python -m unittest discover tests"""
import asyncio
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from homeassistant.helpers.llm import ToolResult  # must be imported before ollama
from ollama import Message

from history_fix import dated, expire, forget, recap


def call(name):
    return Message.ToolCall(function=Message.ToolCall.Function(name=name, arguments={}))


SYSTEM = Message(role="system", content="rules")
READ = [Message(role="user", content="Is the front door locked?"),
        Message(role="assistant", tool_calls=[call("homeassistant__GetLiveContext")]),
        Message(role="tool", content='{"data": "state: locked", "error": false}'),
        Message(role="assistant", content="Yes, the front door is locked.")]
ACTION = [Message(role="user", content="Turn on the bed light."),
          Message(role="assistant", tool_calls=[call("HassTurnOn")]),
          Message(role="tool", content="done"),
          Message(role="assistant", content="It is on.")]
BOTH = [Message(role="user", content="Read and act."),
        Message(role="assistant", tool_calls=[call("HassTurnOn"), call("homeassistant__GetLiveContext")]),
        Message(role="tool", content="done"),
        Message(role="tool", content="state: locked"),
        Message(role="assistant", content="Locked.")]
FAILED = [Message(role="user", content="Is the AC on?"),
          Message(role="assistant", tool_calls=[call("homeassistant__GetLiveContext")]),
          Message(role="tool", content='{"data": {"error": "No matching area"}, "error": true}'),
          Message(role="assistant", content="The AC area does not exist.")]
NOW = [Message(role="user", content="Is the front door locked?")]


def text(messages):
    return " ".join(m.content or "" for m in messages[1:])


class Fixes(unittest.TestCase):
    def test_first_question_is_untouched(self):
        for fix in (forget, expire, recap):
            self.assertEqual(fix([SYSTEM, *NOW]), [SYSTEM, *NOW])

    def test_turn_in_progress_is_untouched(self):
        for fix in (forget, expire, recap):
            self.assertEqual(fix([SYSTEM, *READ]), [SYSTEM, *READ])

    def test_old_value_is_gone(self):
        for fix in (forget, expire, recap):
            self.assertNotIn("is locked.", text(fix([SYSTEM, *READ, *READ, *NOW])))
            self.assertNotIn("state: locked", text(fix([SYSTEM, *READ, *BOTH, *NOW])))

    def test_turns_that_did_not_read_are_kept(self):
        for fix in (forget, expire, recap):
            self.assertEqual(fix([SYSTEM, *ACTION, *NOW]), [SYSTEM, *ACTION, *NOW])

    def test_a_failed_reading_is_kept_so_the_model_can_correct_it(self):
        for fix in (forget, expire, recap):
            self.assertEqual(fix([SYSTEM, *FAILED, *NOW]), [SYSTEM, *FAILED, *NOW])

    def test_a_good_reading_after_a_failed_one_is_dropped(self):
        turn = [*FAILED[:3], *READ[1:]]
        for fix in (forget, expire, recap):
            self.assertNotIn("state: locked", text(fix([SYSTEM, *turn, *NOW])))

    def test_forget_drops_the_question_and_expire_keeps_it(self):
        self.assertEqual(forget([SYSTEM, *READ, *NOW]), [SYSTEM, *NOW])
        kept = expire([SYSTEM, *READ, *NOW])
        self.assertEqual([m.role for m in kept], ["system", "user", "assistant", "tool", "user"])
        self.assertEqual(kept[1], READ[0])

    def test_expire_keeps_the_result_of_actions(self):
        tools = [m.content for m in expire([SYSTEM, *BOTH, *NOW]) if m.role == "tool"]
        self.assertEqual(tools[0], "done")
        self.assertIn("Expired", tools[1])

    def test_recap_reminds_the_question_once(self):
        sent = recap([SYSTEM, *READ, *READ, Message(role="user", content="And the kitchen door?")])
        self.assertEqual(len(sent), 2)
        self.assertEqual(sent[1].content.count("Is the front door locked?"), 1)
        self.assertTrue(sent[1].content.endswith("And the kitchen door?"))

    def test_dated_only_adds_the_time(self):
        async def read():
            return ToolResult(data={"result": "state: locked"})
        result = asyncio.run(dated(read)())
        self.assertRegex(result.data.pop("read_at"), r"^\d\d:\d\d:\d\d$")
        self.assertEqual(result, asyncio.run(read()))


if __name__ == "__main__":
    unittest.main()
