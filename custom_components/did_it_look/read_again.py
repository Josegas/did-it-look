"""Do not ask the model to look again. Look for it.

Before the model answers, every earlier reading of the conversation is taken again. If something changed, the new
reading goes at the end of the conversation, as if the model had just asked for it. Nothing old is removed or
rewritten, so the assistant can also say that it changed.

A reading can also fail because the model asks for the area "Front Door", which is a device. It may repeat that
mistake until the end of the conversation, so when an area does not exist, the code looks for a device with that name.
"""
import asyncio
import base64
import dataclasses
import functools

from homeassistant.components.conversation.chat_log import AssistantContent
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar, intent, llm

READ_TOOL = "GetLiveContext"
# Gemini signs its calls and rejects one without a signature. This is what Google documents for a call that the
# program made: https://ai.google.dev/gemini-api/docs/generate-content/thought-signatures
NOT_FROM_THE_MODEL = base64.b64encode(b"skip_thought_signature_validator").decode()


def _readings(content):
    """Return {what was asked: (the message that asked for it, the call, its last result)}."""
    calls = {call.id: (c, call) for c in content if c.role == "assistant" for call in c.tool_calls or ()}
    return {repr(sorted(calls[c.tool_call_id][1].tool_args.items())): (*calls[c.tool_call_id], c.result) for c in content
            if c.role == "tool_result" and READ_TOOL in c.tool_name and c.tool_call_id in calls}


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


async def read_again(log):
    """Take every earlier reading again, and add the ones that changed."""
    for message, call, before in _readings(log.content).values():
        now = await _read(log, call)
        if now == before:
            continue
        # Some services check the shape of the id, so the new one looks like the one that the model used.
        again = llm.ToolInput(call.tool_name, call.tool_args, id=f"{call.id[:-3]}{len(log.content):03}")
        taken = asyncio.get_running_loop().create_future()
        taken.set_result(now)
        new = AssistantContent(message.agent_id, tool_calls=[again], native=_mark(message.native))
        async for _ in log.async_add_assistant_content(new, tool_call_tasks={again.id: taken}):
            pass


def wrap(handle_chat_log):
    """Wrap the method that sends the chat log to the model."""
    @functools.wraps(handle_chat_log)
    async def with_fresh_readings(self, *args, **kwargs):
        # Home Assistant Cloud sends the kind of task first, and then the log.
        log = next(a for a in (*args, *kwargs.values()) if hasattr(a, "llm_api"))
        if log.llm_api:
            await read_again(log)
        return await handle_chat_log(self, *args, **kwargs)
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
