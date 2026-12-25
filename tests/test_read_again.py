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
    AssistantContent, ChatLog, SystemContent, ToolResultContent, UserContent)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm

import read_again


@dataclasses.dataclass
class Native:
    thinking_signature: str | None = None


@dataclasses.dataclass
class Part:
    part_type: str
    index: int
    thought_signature: str | None = None


@dataclasses.dataclass
class Google:
    part_details: list[Part]


class House:
    """A house with three doors, and a model that reads a door only when it has no reading of it.

    It signs its thinking together with everything before it, like Claude, and rejects the whole conversation if
    something before that thinking changed.
    """

    def __init__(self):
        self.doors, self.read_count, self.offline = dict.fromkeys(("front", "back", "kitchen"), "locked"), 0, False
        self.log = ChatLog(types.SimpleNamespace(data={}), "conversation", [SystemContent(content="rules")], llm_api=self)
        self.answer = read_again.wrap(House._model)

    async def async_call_tool(self, tool_input):
        self.read_count += 1
        door = tool_input.tool_args["name"]
        if door not in self.doors:
            raise HomeAssistantError(f"no {door}")
        return llm.ToolResult(data={"door": door, "state": self.doors[door]})

    def _sign(self, content):
        before = []
        for c in content:
            if signature := c.role == "assistant" and c.native and c.native.thinking_signature:
                if signature != tuple(before):
                    raise AssertionError("400: the thinking is bound to a different conversation")
            before.append((c.role, repr(c.result.data if c.role == "tool_result" else (c.content, getattr(c, "tool_calls", None)))))
        return Native(tuple(before))

    async def _model(self, log):
        self.sent = list(log.content)
        door = [c.content for c in log.content if c.role == "user"][-1]
        reading = lambda: [c.result.data.get("state", "gone") for c in log.content
                           if c.role == "tool_result" and door in str(c.result.data)]
        if not reading():
            call = llm.ToolInput("homeassistant__GetLiveContext", {"name": door})
            log.content.append(AssistantContent(agent_id="a", thinking_content="Let me see.", tool_calls=[call],
                                                native=self._sign(log.content)))
            log.content.append(ToolResultContent(agent_id="a", tool_call_id=call.id, tool_name=call.tool_name,
                                                 result=await self.async_call_tool(call)))
            if self.offline:
                raise ConnectionError
        log.content.append(AssistantContent(agent_id="a", content=reading()[-1], native=self._sign(log.content)))

    async def ask(self, door="front"):
        self.log.content.append(UserContent(content=door))
        self.before = list(self.log.content)
        await self.answer(self, self.log)
        return self.log.content[-1].content


class ReadAgain(unittest.IsolatedAsyncioTestCase):
    async def test_the_answer_follows_the_lock(self):
        house = House()
        for state in ("locked", "unlocked", "unlocked", "locked", "unlocked"):
            house.doors["front"] = state
            self.assertEqual(await house.ask(), state)

    async def test_the_log_may_not_come_first(self):
        house = House()
        answer = read_again.wrap(lambda self, kind, log: self._model(log))  # as in Home Assistant Cloud
        house.answer = lambda house, log: answer(house, "conversation", log)
        await house.ask()
        house.doors["front"] = "unlocked"
        self.assertEqual(await house.ask(), "unlocked")

    async def test_if_nothing_changed_nothing_is_added(self):
        house = House()
        for _ in range(3):
            await house.ask()
            self.assertEqual(house.sent, house.before)
        self.assertEqual(house.read_count, 3)  # but it did look, once per question

    async def test_what_changed_goes_at_the_end_and_the_rest_stays(self):
        house = House()
        await house.ask("front")
        await house.ask("back")
        house.doors["front"] = "unlocked"
        await house.ask("front")
        self.assertEqual(house.sent[:-2], house.before)  # the old reading, the old answers and the question
        call, result = house.sent[-2:]
        self.assertEqual([c.tool_args for c in call.tool_calls], [{"name": "front"}])
        self.assertEqual((result.tool_call_id, result.result.data["state"]), (call.tool_calls[0].id, "unlocked"))
        self.assertEqual(house.log.content[:len(house.sent)], house.sent)  # Home Assistant keeps it too
        await house.ask("front")
        self.assertEqual(house.sent, house.before)  # and it is not added twice

    async def test_a_door_that_is_gone(self):
        house = House()
        await house.ask()
        del house.doors["front"]
        self.assertEqual(await house.ask(), "gone")

    async def test_claude_never_gets_a_conversation_that_it_would_reject(self):
        for seed in range(300):
            chance, house = random.Random(seed), House()
            for turn in range(12):
                for door in house.doors:
                    if chance.random() < 0.2:  # someone moves it by hand
                        house.doors[door] = "unlocked" if house.doors[door] == "locked" else "locked"
                door, house.offline = chance.choice(list(house.doors)), chance.random() < 0.1
                with self.subTest(seed=seed, turn=turn), contextlib.suppress(ConnectionError):  # it read, but did not answer
                    self.assertEqual(await house.ask(door), house.doors[door])


class NewCall(unittest.IsolatedAsyncioTestCase):
    """The new reading needs a call, and that call must look like the ones of the model."""

    async def change(self, native=None, call_id="toolu_01CswdEQBMshySk6Y9DFKrfq"):
        house = House()
        call = llm.ToolInput("homeassistant__GetLiveContext", {"name": "front"}, id=call_id)
        house.log.content += [
            UserContent(content="front"), AssistantContent(agent_id="a", tool_calls=[call], native=native),
            ToolResultContent("a", call.id, call.tool_name, await house.async_call_tool(call)),
            AssistantContent(agent_id="a", content="locked"), UserContent(content="front")]
        house.doors["front"] = "unlocked"
        await read_again.read_again(house.log)
        return house.log.content[-2]

    async def test_the_id_is_new_and_has_the_same_shape(self):
        for old in ("toolu_01CswdEQBMshySk6Y9DFKrfq", "call_abc123", "D681PevKs"):  # Claude, OpenAI, Mistral
            new = (await self.change(call_id=old)).tool_calls[0].id
            self.assertNotEqual(new, old)
            self.assertEqual((len(new), new[:-3]), (len(old), old[:-3]))

    async def test_only_google_gets_a_mark(self):
        for native in (None, Native("signature"), Google([]), Google([Part("text", 0, "signature")])):
            with self.subTest(native):
                self.assertIsNone((await self.change(native)).native)
        native = Google([Part("thought", 0, "a"), Part("function_call", 1, "b")])
        mark = (await self.change(native)).native
        self.assertEqual(mark, Google([Part("function_call", 0, "c2tpcF90aG91Z2h0X3NpZ25hdHVyZV92YWxpZGF0b3I=")]))
        self.assertEqual(native.part_details[1], Part("function_call", 1, "b"))  # the old one stays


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
        with mock.patch.object(read_again.ar, "async_get", return_value=areas):
            return (await read_again.wrap_tool(tool)(None, None, llm.ToolInput("GetLiveContext", args), None)).data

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
