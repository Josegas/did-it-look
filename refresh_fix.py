"""An earlier attempt: put the new readings where the old ones were.

Before the model answers, every earlier reading of the conversation is taken again and replaces the old one. An
earlier answer stays only if the readings it was based on are still the same.

The state was always right, but the model could not know that it had changed. Asked "Did I lock the front door?",
Claude said "No, the front door is still unlocked" about a door that had been locked a moment before.

Claude signs its thinking together with everything that came before it, and its API rejects the whole request if that
changed. So when an old reading changes, the thinking of the earlier turns is left out.
"""
import dataclasses
import functools

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm

READ_TOOL = "GetLiveContext"


def _readings(content):
    """Return {position of a good reading: the call that asked for it}."""
    calls = {call.id: call for c in content if c.role == "assistant" for call in c.tool_calls or ()}
    return {i: calls[c.tool_call_id] for i, c in enumerate(content)
            if c.role == "tool_result" and READ_TOOL in c.tool_name and not c.result.error and c.tool_call_id in calls}


def _key(call):
    return repr(sorted(call.tool_args.items()))


async def _read(log, call):
    try:
        return await log.llm_api.async_call_tool(llm.ToolInput(call.tool_name, call.tool_args))
    except HomeAssistantError as err:
        return llm.ToolResult(data={"error": str(err)}, error=True)


def _without_thinking(c):
    signed = {name: None for name in ("thinking_signature", "redacted_thinking") if getattr(getattr(c, "native", None), name, None)}
    return dataclasses.replace(c, thinking_content=None, native=dataclasses.replace(c.native, **signed)) if signed else c


async def refresh(log):
    """Return the content with fresh readings, and those readings."""
    question = max(i for i, c in enumerate(log.content) if c.role == "user")
    past, fresh = _readings(log.content[:question]), {}
    for call in past.values():
        if _key(call) not in fresh:
            fresh[_key(call)] = await _read(log, call)
    based_on, content, still_true = getattr(log, "based_on", {}), [], True
    for i, c in enumerate(log.content[:question]):
        if c.role == "user":
            still_true = all(fresh.get(key) == result for key, result in based_on.get(c.created, {}).items())
        elif i in past and c.result != fresh[_key(past[i])]:
            c = dataclasses.replace(c, result=fresh[_key(past[i])])
        elif c.role == "assistant" and not c.tool_calls and not still_true:
            continue
        content.append(c)
    # Once it changed, never send that thinking again: what came later was signed over the new version.
    log.rewritten = getattr(log, "rewritten", False) or content != log.content[:question]
    if log.rewritten:
        content = [_without_thinking(c) for c in content]
    return content + log.content[question:], fresh


def wrap(handle_chat_log):
    """Wrap the method that sends the chat log to the model."""
    @functools.wraps(handle_chat_log)
    async def with_fresh_readings(self, *args, **kwargs):
        # Home Assistant Cloud sends the kind of task first, and then the log.
        log = next(a for a in (*args, *kwargs.values()) if hasattr(a, "llm_api"))
        if not log.llm_api:
            return await handle_chat_log(self, *args, **kwargs)
        original = log.content
        log.content, fresh = await refresh(log)
        sent = len(log.content)
        try:
            return await handle_chat_log(self, *args, **kwargs)
        finally:
            new = log.content[sent:]
            log.content = original + new
            # Remember what this answer was based on, to know later if it is still true.
            fresh |= {_key(call): new[i].result for i, call in _readings(new).items()}
            asked = max((c for c in original if c.role == "user"), key=lambda c: c.created)
            log.based_on = getattr(log, "based_on", {}) | {asked.created: fresh}
    return with_fresh_readings
