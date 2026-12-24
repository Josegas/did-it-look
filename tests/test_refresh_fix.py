"""Run: python -m unittest discover tests"""
import contextlib
import dataclasses
import os
import random
import sys
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "custom_components", "did_it_look"))

from homeassistant.components.conversation.chat_log import (
    AssistantContent, SystemContent, ToolResultContent, UserContent)
from homeassistant.helpers import llm

import refresh_fix


class House:
    """A house with one lock, and a model that reads it only when it has no reading."""

    def __init__(self):
        self.state, self.read_count, self.sent = "locked", 0, []
        self.log = types.SimpleNamespace(content=[SystemContent(content="rules")], llm_api=self)
        self.answer = refresh_fix.wrap(House._model)

    async def async_call_tool(self, tool_input):
        self.read_count += 1
        return llm.ToolResult(data={"state": self.state})

    async def _model(self, log):
        self.sent = list(log.content)
        if not any(c.role == "tool_result" for c in log.content):
            call = llm.ToolInput("homeassistant__GetLiveContext", {"name": "Front Door"})
            log.content.append(AssistantContent(agent_id="a", tool_calls=[call]))
            log.content.append(ToolResultContent(agent_id="a", tool_call_id=call.id, tool_name=call.tool_name,
                                                 result=await self.async_call_tool(call)))
        last = [c for c in log.content if c.role == "tool_result"][-1]
        log.content.append(AssistantContent(agent_id="a", content=f"It is {last.result.data['state']}."))

    async def ask(self, question="Is the front door locked?"):
        self.log.content.append(UserContent(content=question))
        await self.answer(self, self.log)
        return self.log.content[-1].content

    def old_answers(self):
        return [c.content for c in self.sent if c.role == "assistant" and c.content]


@dataclasses.dataclass
class Native:
    thinking_signature: str | None = None
    redacted_thinking: str | None = None


class Claude:
    """A house with three doors, and a model that signs its thinking together with everything before it.

    Like the real one, it rejects the whole conversation if something before that thinking changed.
    """

    def __init__(self):
        self.doors, self.kept, self.offline = dict.fromkeys(("front", "back", "kitchen"), "locked"), 0, False
        self.log = types.SimpleNamespace(content=[SystemContent(content="rules")], llm_api=self)
        self.answer = refresh_fix.wrap(Claude._model)

    async def async_call_tool(self, tool_input):
        door = tool_input.tool_args["name"]
        return llm.ToolResult(data={"door": door, "state": self.doors[door]})

    def _sign(self, content):
        before, last, self.kept = [], None, 0
        for c in content:
            if signature := c.role == "assistant" and c.native.thinking_signature:
                if signature != (tuple(before), last):
                    raise AssertionError("400: the thinking is bound to a different conversation")
                last, self.kept = signature, self.kept + 1
            before.append((c.role, repr(c.result.data if c.role == "tool_result" else (c.content, getattr(c, "tool_calls", None)))))
        return Native((tuple(before), last))

    async def _model(self, log):
        door = log.content[-1].content
        reading = lambda: [c.result.data["state"] for c in log.content if c.role == "tool_result" and c.result.data["door"] == door]
        if not reading():
            call = llm.ToolInput("homeassistant__GetLiveContext", {"name": door})
            log.content.append(AssistantContent(agent_id="a", thinking_content="Let me see.", tool_calls=[call],
                                                native=self._sign(log.content)))
            log.content.append(ToolResultContent(agent_id="a", tool_call_id=call.id, tool_name=call.tool_name,
                                                 result=await self.async_call_tool(call)))
            if self.offline:
                raise ConnectionError
        log.content.append(AssistantContent(agent_id="a", content=reading()[-1], thinking_content="I see.",
                                            native=self._sign(log.content)))

    async def ask(self, door):
        self.log.content.append(UserContent(content=door))
        await self.answer(self, self.log)
        return self.log.content[-1].content


class SignedThinking(unittest.IsolatedAsyncioTestCase):
    async def test_claude_never_gets_a_conversation_that_it_would_reject(self):
        for seed in range(300):
            chance, house = random.Random(seed), Claude()
            for turn in range(12):
                for door in house.doors:
                    if chance.random() < 0.2:  # someone moves it by hand
                        house.doors[door] = "unlocked" if house.doors[door] == "locked" else "locked"
                door, house.offline = chance.choice(list(house.doors)), chance.random() < 0.1
                with self.subTest(seed=seed, turn=turn), contextlib.suppress(ConnectionError):  # it read, but did not answer
                    self.assertEqual(await house.ask(door), house.doors[door])

    async def test_if_nothing_changed_it_keeps_its_thinking(self):
        house = Claude()
        for door in ("front", "back", "front"):
            await house.ask(door)
        self.assertEqual(house.kept, 4)  # two for each door that it read

    async def test_the_log_keeps_the_thinking(self):
        house = Claude()
        await house.ask("front")
        await house.ask("back")
        house.doors["front"] = "unlocked"
        await house.ask("front")
        self.assertTrue(all(c.native.thinking_signature for c in house.log.content if c.role == "assistant"))


class Refresh(unittest.IsolatedAsyncioTestCase):
    async def test_the_answer_follows_the_lock(self):
        house = House()
        for state in ("locked", "unlocked", "unlocked", "locked", "unlocked"):
            house.state = state
            self.assertEqual(await house.ask(), f"It is {state}.")

    async def test_the_log_may_not_come_first(self):
        house = House()
        answer = refresh_fix.wrap(lambda self, kind, log: self._model(log))  # as in Home Assistant Cloud
        house.answer = lambda house, log: answer(house, "conversation", log)
        await house.ask()
        house.state = "unlocked"
        self.assertEqual(await house.ask(), "It is unlocked.")

    async def test_answers_that_are_still_true_stay(self):
        house = House()
        await house.ask()
        await house.ask()
        await house.ask()
        self.assertEqual(house.old_answers(), ["It is locked.", "It is locked."])

    async def test_answers_that_are_no_longer_true_are_dropped(self):
        house = House()
        await house.ask()
        await house.ask()  # answered from the history, without a call of its own
        house.state = "unlocked"
        await house.ask()
        self.assertEqual(house.old_answers(), [])
        house.state = "locked"
        await house.ask()
        self.assertEqual(house.old_answers(), ["It is locked.", "It is locked."])

    async def test_every_question_stays_and_the_log_keeps_the_original(self):
        house = House()
        for state in ("locked", "unlocked", "locked"):
            house.state = state
            await house.ask()
        self.assertEqual(sum(c.role == "user" for c in house.sent), 3)
        self.assertEqual([c.content for c in house.log.content if c.role == "assistant" and c.content],
                         ["It is locked.", "It is unlocked.", "It is locked."])

    async def test_if_nothing_changed_the_model_gets_the_same_conversation(self):
        house = House()
        for _ in range(3):
            await house.ask()
        seen = lambda contents: [(c.role, c.result.data if c.role == "tool_result" else c.content) for c in contents]
        self.assertEqual(seen(house.sent), seen(house.log.content[:len(house.sent)]))

    async def test_one_reading_per_question(self):
        house = House()
        for _ in range(4):
            await house.ask()
        self.assertEqual(house.read_count, 4)


class WrongArea(unittest.IsolatedAsyncioTestCase):
    """A house with a front door and one area, the kitchen. There is no lock in the kitchen."""

    async def read(self, **args):
        self.calls = []

        async def tool(_, hass, tool_input, llm_context):
            self.calls.append(tool_input.tool_args)
            if tool_input.tool_args == {"name": "Front Door", "domain": "lock"}:
                return llm.ToolResult(data={"result": "names: Front Door"})
            return llm.ToolResult(data={"error": f"nothing for {tool_input.tool_args}"}, error=True)

        kitchen = types.SimpleNamespace(id="kitchen", name="Kitchen", aliases=set())
        areas = types.SimpleNamespace(async_list_areas=lambda: [kitchen])
        with mock.patch.object(refresh_fix.ar, "async_get", return_value=areas):
            return (await refresh_fix.wrap_tool(tool)(None, None, llm.ToolInput("GetLiveContext", args), None)).data

    async def assertSameErrorAsAlways(self, **args):
        self.assertEqual(await self.read(**args), {"error": f"nothing for {args}"})

    async def test_an_area_that_does_not_exist_is_searched_as_a_name(self):
        self.assertEqual(await self.read(area="Front Door", domain="lock"), {"result": "names: Front Door"})

    async def test_an_area_that_is_part_of_the_name_is_dropped(self):
        found = await self.read(area="Front", name="Front Door", domain="lock")
        self.assertEqual(found, {"result": "names: Front Door"})

    async def test_the_front_door_is_not_an_answer_about_the_back(self):
        await self.assertSameErrorAsAlways(area="back", name="Front Door", domain="lock")

    async def test_if_there_is_no_such_device_the_error_is_the_same_as_always(self):
        await self.assertSameErrorAsAlways(area="Garage", domain="light")

    async def test_an_area_that_exists_is_respected(self):
        await self.assertSameErrorAsAlways(area="kitchen", name="Front Door", domain="lock")
        self.assertEqual(len(self.calls), 1)

    async def test_without_an_area_nothing_changes(self):
        await self.assertSameErrorAsAlways(area="", name="Attic Fan", domain="fan")
        await self.assertSameErrorAsAlways(name="Attic Fan", domain="fan")
        self.assertEqual(len(self.calls), 1)

    async def test_a_good_reading_is_not_repeated(self):
        await self.read(name="Front Door", domain="lock")
        self.assertEqual(len(self.calls), 1)


if __name__ == "__main__":
    unittest.main()
