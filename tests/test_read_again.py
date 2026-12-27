"""Run: python -m unittest discover tests"""
import contextlib
import dataclasses
import os
import random
import sys
import types
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "custom_components", "did_it_look"), ROOT]

from homeassistant.components.conversation.chat_log import (
    AssistantContent, ChatLog, SystemContent, ToolResultContent, UserContent)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm
from homeassistant.util import yaml

import first_fix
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
        self.llm_context = types.SimpleNamespace(assistant="conversation")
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


def devices_of(house):
    """What Home Assistant says that the assistant can see."""
    return mock.patch.object(read_again, "async_get_exposed_entities", side_effect=lambda hass, assistant: dict(enumerate(house())))


class SmallHouse(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        patch = devices_of(lambda: [{"names": door, "domain": "lock"} for door in ("front", "back", "kitchen")])
        patch.start()
        self.addCleanup(patch.stop)


class ReadAgain(SmallHouse):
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


def _yaml(result):
    """Return {device: state} of a reading."""
    return {d["names"]: d["state"] for d in yaml.parse_yaml(result.data["result"].partition("\n")[2]) or ()}


class BigHouse(unittest.IsolatedAsyncioTestCase):
    """The model read every device at once, in the same words that Home Assistant uses."""

    llm_context = types.SimpleNamespace(assistant="conversation")
    tools = [types.SimpleNamespace(name="homeassistant__HassTurnOff"), types.SimpleNamespace(name="homeassistant__GetLiveContext")]

    def setUp(self):
        self.house = {f"{room} {thing}": "20" for thing in ("Temperature", "Humidity") for room in (
            "Office", "Attic", "Studio", "Nursery", "Hallway", "Basement", "Bathroom", "Guest Room")}
        self.house |= {"Front Door Lock": "locked", "Garage Door": "closed", "Bed Light": "on"}
        self.error = False
        patch = devices_of(self.devices)
        patch.start()
        self.addCleanup(patch.stop)

    def devices(self):
        kind = {"Lock": "lock", "Door": "cover", "Light": "light"}
        return [{"names": n, "domain": kind.get(n.split()[-1], "sensor"), "state": s, "areas": "Home"} for n, s in self.house.items()]

    async def async_call_tool(self, tool_input):
        if self.error:
            return llm.ToolResult(data={"error": "Offline"}, error=True)
        args = tool_input.tool_args if tool_input else {}
        found = [d for d in self.devices() if args.get("name", "") in d["names"] and d["domain"] in args.get("domain", d["domain"])]
        return llm.ToolResult(data={"result": "\n".join([
            "Live Context: An overview of the areas and the devices in this smart home:", yaml.dump(found)])})

    async def start(self, *calls, question="How is the house?"):
        self.log = ChatLog(types.SimpleNamespace(data={}), "conversation", [UserContent(content=question)], llm_api=self)
        for i, args in enumerate(calls or [{}]):
            call = llm.ToolInput("homeassistant__GetLiveContext", args, id=f"call_abc{i}00")
            self.log.content += [AssistantContent(agent_id="a", tool_calls=[call]),
                                 ToolResultContent("a", call.id, call.tool_name, await self.async_call_tool(call))]
        self.log.content.append(AssistantContent(agent_id="a", content="Fine."))

    async def ask(self, question):
        """Return what the conversation gets (before the question, after it)."""
        old = [id(c) for c in self.log.content]
        self.log.content.append(UserContent(content=question))
        await read_again.read_again(self.log)
        at = [i for i, c in enumerate(self.log.content) if c.role == "user"][-1]
        text = lambda content: [c.result.data.get("result", "error") for c in content if c.role == "tool_result" and id(c) not in old]
        found = text(self.log.content[:at]), text(self.log.content[at:])
        self.log.content.append(AssistantContent(agent_id="a", content="Fine."))
        return found

    def move(self, args):
        """The model moves something. What the house does is another matter."""
        call = llm.ToolInput("homeassistant__HassTurnOff", args, id=f"call_mov{len(self.log.content):03}")
        self.log.content += [UserContent(content="Do it."), AssistantContent(agent_id="a", tool_calls=[call]),
                             ToolResultContent("a", call.id, call.tool_name, llm.ToolResult(data={"success": True})),
                             AssistantContent(agent_id="a", content="Done.")]

    async def test_what_the_model_moved_is_read_when_somebody_asks(self):
        """It says "I turned it off", but somebody turned it on again. The last reading said that it was on, so nothing changed."""
        for read_before in (True, False):
            with self.subTest(read_before=read_before):
                await self.start()
                if not read_before:
                    self.log.content = [UserContent(content="Hello"), AssistantContent(agent_id="a", content="Hello")]
                self.move({"name": "Bed Light"})
                self.assertEqual(await self.ask("Is the garage door open?"), ([], []))
                before, [after] = await self.ask("Is the bed light on?")
                self.assertEqual((before, after.count("names:")), ([], 1))
                self.assertIn("state: 'on'", after)
                self.assertEqual(await self.ask("Is the bed light on?"), ([], []))  # once is enough
                self.move({"name": "Bed Light"})
                self.assertEqual(len((await self.ask("Did I leave the bed light on?"))[1]), 1)

    async def test_when_it_moved_many_only_the_one_of_the_question_is_read(self):
        await self.start({"name": "Bed Light"})
        self.move({"domain": ["sensor"]})
        for room in ("Office", "Attic"):
            before, [after] = await self.ask(f"What is the {room} temperature?")
            self.assertEqual((before, after.count("names:")), ([], 1))
            self.assertIn(f"{room} Temperature", after)
            self.assertEqual(await self.ask(f"What is the {room} temperature?"), ([], []))

    async def test_it_does_not_read_twice_what_it_read_and_moved(self):
        await self.start({"name": "Front Door"})
        self.move({"name": "Front Door", "domain": ["lock"]})
        self.house["Front Door Lock"] = "unlocked"
        self.assertEqual(len((await self.ask("Is the front door locked?"))[1]), 1)

    async def test_what_is_not_a_device_is_not_read(self):
        await self.start()
        for args in ({"name": "pizza", "minutes": 10}, {"minutes": 10}, {"name": 5}, {"area": ["Home"]}):
            self.move(args)
        self.assertEqual(await self.ask("Is the bed light on?"), ([], []))
        self.error = True
        self.log.content = self.log.content[-4:]
        self.move({"name": "Bed Light"})
        self.assertEqual(await self.ask("Is the bed light on?"), ([], []))

    async def test_turn_it_off_is_only_about_the_device_before_it(self):
        await self.start()
        self.house |= {"Office Temperature": "25", "Attic Humidity": "25"}
        await self.ask("Is the bed light on?")
        for order in ("Turn it off.", "Please switch that off", "Did you turn it off?"):
            self.assertEqual(await self.ask(order), ([], []), order)
        [before], after = await self.ask("Is it cold upstairs?")  # this "it" is not the lamp
        self.assertEqual((before.count("names:"), after), (2, []))

    async def test_what_the_question_names_goes_after_it_and_without_the_rest(self):
        await self.start()
        self.assertEqual(await self.ask("Is the front door locked?"), ([], []))
        self.house |= {"Front Door Lock": "unlocked", "Office Temperature": "25"}
        before, [after] = await self.ask("Did I lock the front door?")
        self.assertEqual(before, [])
        self.assertTrue(after.startswith(read_again.CHANGED))
        self.assertIn("names: Front Door Lock\n", after)
        self.assertIn("state: unlocked\n", after)
        self.assertNotIn("Temperature", after)
        self.assertEqual(await self.ask("Did I lock the front door?"), ([], []))  # and it is not added twice

    async def test_locked_is_about_a_lock(self):
        self.house["Entrance Light"] = "off"
        await self.start()
        self.house["Front Door Lock"] = "unlocked"
        _, [after] = await self.ask("Is the entrance locked?")
        self.assertIn("Front Door Lock", after)

    async def test_what_did_not_matter_is_told_when_it_does(self):
        await self.start()
        self.house["Office Temperature"] = "25"
        self.assertEqual(await self.ask("Is the bed light on?"), ([], []))
        _, [after] = await self.ask("What is the temperature in the office?")
        self.assertIn("'25'", after)

    async def test_what_looks_like_it_goes_before_the_question(self):
        await self.start()
        self.house |= {"Attic Temperature": "25", "Bed Light": "off"}
        [before], after = await self.ask("What is the office temperature?")
        self.assertIn("Attic Temperature", before)
        self.assertNotIn("Bed Light", before)
        self.assertEqual(after, [])

    async def test_a_question_that_names_nothing_is_about_the_one_before(self):
        await self.start()
        await self.ask("Is the bed light on?")
        self.house |= {"Bed Light": "off", "Office Temperature": "25"}
        [before], [after] = await self.ask("Are you sure?")
        self.assertIn("Office Temperature", before)
        self.assertIn("Bed Light", after)
        self.assertNotIn("Office", after)

    async def test_if_nobody_named_anything_everything_goes_after(self):
        await self.start()
        self.house |= {"Bed Light": "off", "Office Temperature": "25"}
        before, [after] = await self.ask("Are you sure?")
        self.assertEqual(before, [])
        self.assertEqual(after.count("names:"), 2)

    async def test_many_short_readings_become_one(self):
        rooms = ("Office", "Attic", "Studio", "Nursery")
        await self.start(*({"name": room} for room in rooms), question="What is the temperature in every room?")
        self.house |= {f"{room} Temperature": "25" for room in rooms}
        [before], after = await self.ask("What is the hallway temperature?")
        self.assertEqual((before.count("names:"), after), (4, []))

    async def test_the_answer_about_a_device_is_never_older_than_the_house(self):
        """Whatever changed and whatever was asked before, the last thing that the conversation says about it is true."""
        for seed in range(150):
            chance = random.Random(seed)
            self.setUp()
            await self.start(*chance.choice(([{}], [{"name": "Office"}, {"name": "Door"}], [{"name": "Bed Light"}, {}])))
            moved = {}  # what the model believes that it did: {device: how many messages there were}
            for turn in range(12):
                if chance.random() < 0.3:
                    args = chance.choice(({"name": "Bed Light"}, {"name": "Door"}, {"domain": ["sensor"]}, {"name": "Office"}))
                    now = _yaml(await self.async_call_tool(types.SimpleNamespace(tool_args=args)))
                    self.move(args)
                    moved |= dict.fromkeys(now, len(self.log.content))
                for name in chance.sample(sorted(self.house), chance.randint(0, 5)):
                    self.house[name] = str(chance.randint(0, 3))
                asked = chance.choice(sorted(self.house))
                await self.ask(chance.choice((f"Is the {asked} fine?", f"And the {asked.lower()}s?")))
                said = [(i, _yaml(c.result)[asked]) for i, c in enumerate(self.log.content)
                        if c.role == "tool_result" and "GetLiveContext" in c.tool_name and asked in _yaml(c.result)]
                with self.subTest(seed=seed, turn=turn, asked=asked):
                    if said:
                        self.assertEqual(str(said[-1][1]), self.house[asked])
                    if asked in moved:  # and it was read after the model moved it
                        self.assertGreaterEqual(said[-1][0], moved[asked])
                calls = [call.id for c in self.log.content if c.role == "assistant" for call in c.tool_calls or ()]
                self.assertEqual(calls, [c.tool_call_id for c in self.log.content if c.role == "tool_result"])
                self.assertEqual(len(calls), len(set(calls)))

    async def test_google_gets_everything_after_the_question(self):
        """It rejects a call right after an answer."""
        await self.start()
        self.log.content[1] = dataclasses.replace(self.log.content[1], native=Google([Part("function_call", 0, "a")]))
        self.house["Attic Temperature"] = "25"
        before, [after] = await self.ask("What is the office temperature?")
        self.assertEqual(before, [])
        self.assertIn("Attic Temperature", after)

    async def test_an_error_is_told_too(self):
        await self.start()
        self.error = True
        self.assertEqual(await self.ask("Is the bed light on?"), ([], ["error"]))

    async def test_two_devices_with_the_same_name_are_two(self):
        text = "Home:\n" + "".join(f"- names: Lamp\n  domain: light\n  state: '{s}'\n" for s in ("on", "off"))
        self.assertEqual(len(read_again._devices(llm.ToolResult(data={"result": text}))), 2)

    async def test_a_short_reading_is_added_whole(self):
        """As in every measurement before this rule: the demo house has nine devices."""
        self.house = dict(list(self.house.items())[-read_again.LONG:])
        await self.start()
        self.house["Front Door Lock"] = "unlocked"
        _, [after] = await self.ask("Is the front door locked?")
        self.assertEqual(after, (await self.async_call_tool(None)).data["result"])

    async def test_in_a_small_house_it_does_the_same_as_the_first_version(self):
        """So what was measured with that one about one device is still true."""
        for seed in range(50):
            chance, logs = random.Random(seed), []
            self.setUp()
            self.house = dict(list(self.house.items())[-9:])
            for _ in range(2):
                await self.start(chance.choice(({}, {"name": "Door"})) if not logs else logs[0].content[1].tool_calls[0].tool_args)
                logs.append(self.log)
            for turn in range(10):
                if chance.random() < 0.5:
                    self.house["Front Door Lock"] = chance.choice(("locked", "unlocked"))
                question = chance.choice(("Is the front door locked?", "Did I lock the front door?", "Are you sure?", "Is it locked now?"))
                for log, version in zip(logs, (first_fix, read_again)):
                    log.content.append(UserContent(content=question))
                    await version.read_again(log)
                    log.content.append(AssistantContent(agent_id="a", content="Fine."))
                with self.subTest(seed=seed, turn=turn):
                    self.assertEqual(*([(c.role, getattr(c, "tool_calls", None), getattr(c, "result", None)) for c in log.content] for log in logs))


class RoomForTheAnswer(unittest.IsolatedAsyncioTestCase):
    """Ollama cuts a conversation that does not fit, but it leaves no room for the answer."""

    def setUp(self):
        self.log = types.SimpleNamespace(llm_api=None, content=[SystemContent(content="rules " * 1000)])
        self.seen = []

    def talk(self, questions, letters=1500):
        for i in range(questions):
            call = llm.ToolInput("homeassistant__GetLiveContext", {}, id=f"call_{i:06}")
            self.log.content += [UserContent(content=f"Question {i}"), AssistantContent(agent_id="a", tool_calls=[call]),
                                 ToolResultContent("a", call.id, call.tool_name, llm.ToolResult(data={"result": "x" * letters})),
                                 AssistantContent(agent_id="a", content="Fine.")]
        self.log.content.append(UserContent(content="The last question"))

    async def send(self, service="ollama", error=None, **settings):
        """Return what the model sees. The conversation of the house must have everything, before and after."""
        async def handle(entity, log):
            self.seen = list(log.content)
            log.content.append(AssistantContent(agent_id="a", content="The answer"))
            if error:
                raise error
        entity = types.SimpleNamespace(entry=types.SimpleNamespace(domain=service), subentry=types.SimpleNamespace(data=settings))
        everything = list(self.log.content)
        try:
            await read_again.wrap(handle)(entity, self.log)
        finally:
            self.assertEqual(self.log.content[:-1], everything)
            self.assertEqual(self.log.content[-1].content, "The answer")
        return self.seen

    async def test_a_short_conversation_is_sent_whole(self):
        self.talk(5)
        self.assertEqual(await self.send(), self.log.content[:-1])

    async def test_the_oldest_questions_go_first_and_whole(self):
        self.talk(20)
        seen = await self.send()
        self.assertEqual(seen[0], self.log.content[0])
        self.assertEqual(seen[1:], self.log.content[-len(seen):-1])
        self.assertEqual(seen[1].role, "user")
        self.assertTrue(5 < sum(c.role == "user" for c in seen) < 20)
        letters = sum(len(c.result.data["result"]) for c in seen if c.role == "tool_result")
        self.assertLess(6000 / 3.7 + letters / 2.9, 8192 - 512)

    async def test_a_bigger_context_fits_more(self):
        self.talk(20)
        self.assertEqual(await self.send(num_ctx=32768), self.log.content[:-1])

    async def test_the_question_always_stays(self):
        self.talk(2, letters=50_000)
        self.assertEqual([c.content for c in (await self.send())[1:]], ["The last question"])

    async def test_other_services_get_everything(self):
        self.talk(20)
        self.assertEqual(await self.send("anthropic"), self.log.content[:-1])

    async def test_an_error_does_not_lose_the_conversation(self):
        self.talk(20)
        with self.assertRaises(ValueError):
            await self.send(error=ValueError())


class NewCall(SmallHouse):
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
