"""The first version of read_again. It is only here to be measured.

It adds every reading that changed after the question. In a house with nine devices it was never wrong because of that.
In one with 89, some thermometer always changes, and the model believes that it already looked: "I don't have
information about the front door". See big_house_test.py and custom_components/did_it_look/read_again.py.
"""
import asyncio
import base64
import dataclasses
import functools

from homeassistant.components.conversation.chat_log import AssistantContent
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm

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
