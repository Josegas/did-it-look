"""Do not ask the model to look again. Look for it.

Before the model answers, every earlier reading of the conversation is taken again. If something changed, the new
reading goes at the end of the conversation, as if the model had just asked for it. Nothing old is removed or
rewritten, so the assistant can also say that it changed.

In a big house, some thermometer always moves. If the question is not about it, nothing is added. And from a reading with
many devices, only the ones that changed are.

The model also remembers what it did: "I locked it". If somebody opens the door later, that is as old as an old reading. So
when a question names something that the model moved, the code reads it.

A reading can also fail because the model asks for the area "Front Door", which is a device. It may repeat that
mistake until the end of the conversation, so when an area does not exist, the code looks for a device with that name.
"""
import asyncio
import base64
import dataclasses
import functools
import re

from homeassistant.components.conversation.chat_log import AssistantContent, ToolResultContent
from homeassistant.components.homeassistant.llm import async_get_exposed_entities
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar, intent, llm
from homeassistant.helpers.json import json_dumps
import probatio

READ_TOOL = "GetLiveContext"
MOVE_IT = re.compile(r"\b(turn|switch|set|put|open|close|lock|unlock|dim|start|stop)\b.*\b(it|them|that|this|those|these)\b", re.I)
LONG = 10  # a reading with more devices than this is long
ANSWER = 512  # tokens
LETTERS = {"rules": 3.7, "talk": 2.9}  # in a token, measured with the local models
CHANGED = "Only the devices that changed since the last reading. The others are the same:"
# Gemini signs its calls and rejects one without a signature. This is what Google documents for a call that the
# program made: https://ai.google.dev/gemini-api/docs/generate-content/thought-signatures
NOT_FROM_THE_MODEL = base64.b64encode(b"skip_thought_signature_validator").decode()


def _devices(result):
    """Return {device: everything that the reading says about it}, or None if the reading is not a list of devices."""
    text = result.data.get("result") if isinstance(result.data, dict) and not result.error else None
    if not isinstance(text, str) or not re.search(r"^- ", text, re.M):
        return None
    found = {}
    for listed in re.split(r"^(?=- )", text, flags=re.M)[1:]:
        who = tuple(re.findall(r"^[- ] (?:names|domain|areas): .*", listed, re.M))
        while who in found:  # two devices can have the same name
            who += ("again",)
        found[who] = listed
    return found


def _readings(content, read_tool=None):
    """Return {what was asked: (the message that asked for it, the call, its last whole result, what was said since)}, and
    the last thing that the conversation says about each device.

    What the model moved is there too, as a reading that never had a result. It says nothing until something is read.
    """
    calls = {call.id: (c, call) for c in content if c.role == "assistant" for call in c.tool_calls or ()}
    asked, known = {}, {}
    for c in content:
        if c.role != "tool_result" or c.tool_call_id not in calls:
            continue
        message, call = calls[c.tool_call_id]
        if READ_TOOL in c.tool_name:
            devices = _devices(c.result) or {}
            for said in [known, *(said for *_, last, said in asked.values() if last is None)]:
                said |= devices
            if not (devices and c.result.data["result"].startswith(CHANGED)):
                asked[repr(sorted(call.tool_args.items()))] = message, call, c.result, known
        elif read_tool:
            kinds = {"name": str, "area": str, "domain": (str, list)}
            if place := {k: call.tool_args[k] for k, kind in kinds.items() if call.tool_args.get(k) and isinstance(call.tool_args[k], kind)}:
                asked[repr(sorted(place.items()))] = message, llm.ToolInput(read_tool, place, id=call.id), None, {}
    return asked, known


def _words(text):
    """Without the plural. And "Is the entrance locked?" is about a lock, even if there is also an "Entrance Light"."""
    return {re.sub(r"^(un)?locked$", "lock", word).removesuffix("s") for word in re.findall(r"\w+", (text or "").lower())}


def _topic(log):
    """Return (the devices that the question names, the ones that share a word with it). None is any device.

    "Turn it off." is about the same as the question before it. "Is everything fine?" names nothing: the question before it
    decides, and any other device can matter too.
    """
    house = async_get_exposed_entities(log.hass, log.llm_api.llm_context.assistant).values()
    questions = [c.content or "" for c in reversed(log.content) if c.role == "user"]
    same = questions and MOVE_IT.search(questions[0])
    questions = [_words(question) for question in questions]
    for question in questions:
        words = {word for word in question if len(word) > 2} - {"the", "and", "for"}
        shared = {d["names"]: len(words & _words(f"{d['names']} {d.get('areas')} {d['domain']}")) for d in house}
        whole = lambda kind: {d["names"] for d in house for name in d.get(kind, "").split(", ") if name and _words(name) <= question}
        # "Is the front door locked?" can also be about a "Front Door Lock"
        if named := whole("names") or whole("areas") or {d for d, n in shared.items() if n and n == max(shared.values())}:
            return named, {d for d, n in shared.items() if n} if question is questions[0] or same else None
    return None, None


async def _read(log, call):
    try:
        return await log.llm_api.async_call_tool(llm.ToolInput(call.tool_name, call.tool_args))
    except HomeAssistantError as err:  # in the same words as Home Assistant
        return llm.ToolResult(data={"error": type(err).__name__, "error_text": str(err)}, error=True)


def _mark(native):
    """Only Google needs a mark. The others accept a call that their model did not make."""
    signed = [d for d in getattr(native, "part_details", ()) if d.part_type == "function_call"]
    return dataclasses.replace(native, part_details=[
        dataclasses.replace(signed[0], index=0, thought_signature=NOT_FROM_THE_MODEL)]) if signed else None


def _reading(log, message, call, result, args=None):
    """Return a call and its result, as if the model had asked for it."""
    # Some services check the shape of the id, so the new one looks like the one that the model used.
    again = llm.ToolInput(call.tool_name, call.tool_args if args is None else args, id=f"{call.id[:-3]}{len(log.content):03}")
    return (AssistantContent(message.agent_id, tool_calls=[again], native=_mark(message.native)),
            ToolResultContent(message.agent_id, again.id, again.tool_name, result))


def _only(devices):
    return llm.ToolResult(data={"result": "\n".join([CHANGED, "".join(devices.values())])})


async def read_again(log):
    """Take the earlier readings again, and add what changed.

    What the question names goes after the question, as if the model had just asked for it. There, the model believes that
    it already looked, so anything else would make it answer "I have no information about the lamp". What the question
    may also be about goes before it. The rest waits for a question that needs it.
    """
    asked, _ = _readings(log.content, next((t.name for t in getattr(log.llm_api, "tools", ()) if READ_TOOL in t.name), None))
    (named, close), whole, after, before = _topic(log), [], {}, {}
    matters = lambda who, topic: topic is None or who[0].partition(": ")[2].strip("'\"") in topic
    for message, call, last, said in asked.values():
        if last and (old := _devices(last)) and not any(matters(who, named) or matters(who, close) for who in old):
            continue
        now = await _read(log, call)
        devices = _devices(now)
        news = {who: text for who, text in (devices or {}).items() if said.get(who) != text and (last or matters(who, named))}
        if not news and (now == last or last is None):
            continue
        if devices is None or len(devices) <= LONG and any(matters(who, named) for who in devices):
            whole.append((message, call, now))
            for *_, other, moved in asked.values():
                if other is None:
                    moved |= devices or {}  # it does not need the same reading twice
            continue
        google = _mark(message.native)  # it does not accept a call right after an answer
        for who, text in news.items():
            if matters(who, named) or matters(who, close):
                (after if google or matters(who, named) else before)[who] = text
        source = message, call
    if before:
        question = max(i for i, c in enumerate(log.content) if c.role == "user")
        log.content[question:question] = _reading(log, *source, _only(before), {})
    for message, call, result in whole + ([(*source, _only(after))] if after else []):
        new, answer = _reading(log, message, call, result)
        taken = asyncio.get_running_loop().create_future()
        taken.set_result(answer.result)
        async for _ in log.async_add_assistant_content(new, tool_call_tasks={answer.tool_call_id: taken}):
            pass


def _oldest(entity, log):
    """Return where the conversation has to start, so that the answer fits after it.

    Home Assistant gives a local model a context of 8,192 tokens. Ollama cuts what does not fit, but it leaves no room for
    the answer, so the model says "Yes, the" or nothing. The readings fill it sooner, so here the oldest questions go
    before that, as Home Assistant does after 20.
    """
    if getattr(getattr(entity, "entry", None), "domain", None) != "ollama":
        return 1
    size = lambda c: len(json_dumps(c.result.data if c.role == "tool_result" else [
        c.content, [call.tool_args for call in getattr(c, "tool_calls", None) or ()]]))
    tools = [[t.name, t.description, probatio.to_openapi(t.parameters, custom_serializer=log.llm_api.custom_serializer)]
             for t in log.llm_api.tools] if log.llm_api else []
    rules = (size(log.content[0]) + len(json_dumps(tools))) / LETTERS["rules"]
    room = entity.subentry.data.get("num_ctx", 8192) - ANSWER - rules
    starts = [1, *[i for i, c in enumerate(log.content) if c.role == "user"][1:]]
    return next((i for i in starts if sum(map(size, log.content[i:])) / LETTERS["talk"] <= room), starts[-1])


def wrap(handle_chat_log):
    """Wrap the method that sends the chat log to the model."""
    @functools.wraps(handle_chat_log)
    async def with_fresh_readings(self, *args, **kwargs):
        # Home Assistant Cloud sends the kind of task first, and then the log.
        log = next(a for a in (*args, *kwargs.values()) if hasattr(a, "llm_api"))
        if log.llm_api:
            await read_again(log)
        start = _oldest(self, log)
        hidden = log.content[1:start]
        del log.content[1:start]
        try:
            return await handle_chat_log(self, *args, **kwargs)
        finally:  # only the model does not see them
            log.content[1:1] = hidden
    return with_fresh_readings


def wrap_tool(async_call):
    """Wrap the tool that reads the house. If the area does not exist, look for a device with that name.

    If there is none, or the model named a different device, it gets the same error as always.
    """
    async def read_by_name(self, hass, tool_input, llm_context):
        result, args = await async_call(self, hass, tool_input, llm_context), dict(tool_input.tool_args)
        area = str(args.pop("area", None) or "").strip()
        if not result.error or not area or any(intent.find_areas(area, ar.async_get(hass))):
            return result
        args["name"] = str(args.get("name") or area)
        if area.lower() not in args["name"].lower():
            return result  # the front door says nothing about the back door
        found = await async_call(self, hass, dataclasses.replace(tool_input, tool_args=args), llm_context)
        return result if found.error else found
    return read_by_name
