"""Did it look? Know when your assistant talks about the house without looking at it.

It works with any AI integration that uses Home Assistant's chat log. After every answer it fires the
event did_it_look_answer, which can turn on a lamp. It can also send the steps to Sentry, and read the
house again before each answer, so there is nothing old to repeat. And when you doubt an answer, the trace
replies and not the assistant.
"""
import asyncio
import contextlib
import contextvars
import dataclasses
import functools
import logging
import time

import probatio

from homeassistant.components import conversation
from homeassistant.components.conversation.chat_log import AssistantContent, async_get_chat_log
from homeassistant.components.homeassistant import llm as ha_llm
from homeassistant.const import Platform, __version__ as HA_VERSION
from homeassistant.helpers import config_validation as cv, intent, llm
from homeassistant.helpers.chat_session import async_get_chat_session
from homeassistant.helpers.discovery import async_load_platform
from homeassistant.helpers.importlib import async_import_module
from homeassistant.helpers.start import async_at_started
from homeassistant.requirements import RequirementsNotFound, async_process_requirements

from . import looked, read_again, testimony

DOMAIN = "did_it_look"
EVENT_ANSWER = "did_it_look_answer"
SENTRY_SDK = "sentry-sdk==3.1.0"  # not in manifest.json: only the houses that send their traces install it
# The chat window stops updating if the whole answer arrives in the same message as "the question started".
NOT_TOO_FAST = 0.03
_LOGGER = logging.getLogger(__name__)
_results = contextvars.ContextVar("did_it_look_results", default=None)  # when, and what the tools returned in this question

DEFAULTS = {"read_again": True, "ask_the_trace": True, "sentry_dsn": None, "send_text": False}
CONFIG_SCHEMA = probatio.Schema({DOMAIN: probatio.Any(None, {
    probatio.Optional("read_again"): cv.boolean,
    probatio.Optional("ask_the_trace"): cv.boolean,
    probatio.Optional("sentry_dsn"): probatio.Any(None, cv.string),
    probatio.Optional("send_text"): cv.boolean,
})}, extra=probatio.ALLOW_EXTRA)


@dataclasses.dataclass
class Running:
    options: dict
    undo: list = dataclasses.field(default_factory=list)  # the steps that leave Home Assistant as it was
    tracing: object = None  # the module sentry_tracing, once Sentry is ready


async def async_setup(hass, config):
    """From configuration.yaml."""
    if DOMAIN in config:
        hass.data[DOMAIN] = _start(hass, DEFAULTS | (config[DOMAIN] or {}))
        hass.async_create_task(async_load_platform(hass, Platform.BINARY_SENSOR, DOMAIN, {}, config))
    return True


async def async_setup_entry(hass, entry):
    """From the screen."""
    if DOMAIN in hass.data:
        _LOGGER.error("It is also in configuration.yaml. Remove one of the two")
        return False
    entry.runtime_data = _start(hass, DEFAULTS | entry.options)
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.BINARY_SENSOR])
    return True


async def async_unload_entry(hass, entry):
    running = entry.runtime_data
    if unloaded := await hass.config_entries.async_unload_platforms(entry, [Platform.BINARY_SENSOR]):
        while running.undo:
            running.undo.pop()()
        if running.tracing:
            await hass.async_add_executor_job(running.tracing.stop)
    return unloaded


def _start(hass, options):
    """Wrap the methods of Home Assistant."""
    running = Running(options)

    def patch(owner, name, wrap):
        original = getattr(owner, name)
        setattr(owner, name, wrap(original))
        running.undo.append(lambda: setattr(owner, name, original))

    patch(llm.APIInstance, "async_call_tool", _keep_results)
    patch(conversation.ConversationEntity, "async_process", functools.partial(_watch, running=running, patch=patch))
    if options["read_again"]:
        patch(ha_llm.GetLiveContextTool, "async_call", read_again.wrap_tool)
    if options["sentry_dsn"]:  # when every AI library is already loaded
        running.undo.append(async_at_started(hass, functools.partial(_start_sentry, running=running)))
    return running


def other_sentry(hass):
    """Home Assistant's own Sentry integration needs another version of the same library, so only one can run."""
    return bool(hass.config_entries.async_entries("sentry", include_ignore=False, include_disabled=False))


async def _start_sentry(hass, running):
    if other_sentry(hass):
        _LOGGER.error("No traces: this house already uses Home Assistant's own Sentry integration, and only one can run")
        return
    try:
        await async_process_requirements(hass, DOMAIN, [SENTRY_SDK], is_built_in=False)
    except RequirementsNotFound:
        _LOGGER.error("No traces: %s could not be installed. Restart Home Assistant to try again", SENTRY_SDK)
        return
    tracing = await async_import_module(hass, f"{__package__}.sentry_tracing")
    await hass.async_add_executor_job(functools.partial(
        tracing.setup, running.options["sentry_dsn"], send_text=running.options["send_text"],
        environment="home", release=f"homeassistant@{HA_VERSION}"))
    if running.undo:
        running.tracing = tracing
    else:  # someone turned it off while it was being installed
        await hass.async_add_executor_job(tracing.stop)


def _keep_results(async_call_tool):
    @functools.wraps(async_call_tool)
    async def call(self, tool_input):
        result = await async_call_tool(self, tool_input)
        if (results := _results.get()) is not None and not result.error:
            results.append((time.monotonic(), result.data))
        return result
    return call


def _watch(async_process, running, patch):
    """Wrap the method that receives every question."""
    fixed, before, records = set(), {}, {}

    @functools.wraps(async_process)
    async def process(self, user_input):
        ai = next((c for c in type(self).__mro__ if "_async_handle_chat_log" in vars(c)), None)
        if ai is None:  # Home Assistant's own agent is not a model: it reads the house every time
            return await async_process(self, user_input)
        if running.options["read_again"] and ai not in fixed:
            fixed.add(ai)
            patch(ai, "_async_handle_chat_log", read_again.wrap)
        with async_get_chat_session(self.hass, user_input.conversation_id, context=user_input.context) as session:
            user_input = dataclasses.replace(user_input, conversation_id=session.conversation_id)
            results = []
            token = _results.set(results)
            tracing = running.tracing.question(user_input.text, session.conversation_id) if running.tracing \
                else contextlib.nullcontext()
            try:
                with tracing as span:
                    try:
                        if reply := _ask_the_trace(self.hass, user_input, session, records, before, span, running):
                            await asyncio.sleep(NOT_TOO_FAST)
                            return reply
                    except Exception:
                        _LOGGER.exception("The trace could not answer, so the assistant will")
                    text = ""  # if the AI fails there is nothing to check, and the lamp must not keep its last color
                    try:
                        answer = await async_process(self, user_input)
                        text = answer.response.speech.get("plain", {}).get("speech", "")
                    finally:
                        try:
                            _check(self.hass, user_input, text, results, before, records, span, running)
                        except Exception:  # a mistake here must never leave the house without an answer
                            _LOGGER.exception("Could not check the answer")
            finally:
                _results.reset(token)
        return answer
    return process


def _devices(hass):
    """What the assistant can see, as Home Assistant describes it to the model, with the state of this moment."""
    return list(ha_llm.async_get_exposed_entities(hass, conversation.DOMAIN).values())


def _ask_the_trace(hass, user_input, session, records, before, span, running):
    """Answer "Did you really check?" without the model. None if the question is a different one."""
    record = records.get(session.conversation_id)
    if not (running.options["ask_the_trace"] and record and user_input.language.startswith("en")):
        return None
    if not (reply := record.answer(user_input.text, _devices(hass))):
        return None
    names = [looked._names(d)[0] for d in reply[1]]
    with running.tracing.look(span, names) if span is not None else contextlib.nullcontext() as step:
        text, devices = record.answer(user_input.text, _devices(hass))
        if step is not None:
            running.tracing.seen(step, {looked._names(d)[0]: testimony.state(d) for d in devices})
    with async_get_chat_log(hass, session, user_input) as log:  # so the assistant knows what you were told
        log.async_add_assistant_content_without_tools(AssistantContent(user_input.agent_id, text))
    before[session.conversation_id] = names or before.get(session.conversation_id, ((),))[0], set(names)
    verdict = looked.Verdict(True if names else None, testimony.state(devices[0]) if len(names) == 1 else None, tuple(names))
    _tell(hass, user_input, text, verdict, span, running, "trace", record.trace_of(devices))
    response = intent.IntentResponse(language=user_input.language)
    response.async_set_speech(text)
    return conversation.ConversationResult(response=response, conversation_id=session.conversation_id)


def _check(hass, user_input, text, results, before, records, span, running):
    conversation_id = user_input.conversation_id
    devices, read_before = before.get(conversation_id, ((), ()))
    data = [result for _, result in results]
    verdict = looked.check(user_input.text, text, _devices(hass), data, devices, user_input.language.startswith("en"), read_before)
    read = looked.names_read(data)
    if not read and (verdict.looked is None or looked.about_the_last_answer(user_input.text)):
        read = read_before  # after a joke or "Did you check?", the last answer about the house is still the same one
    before[conversation_id] = verdict.devices or devices, read
    records.setdefault(conversation_id, testimony.Record()).add(
        user_input.text, text, results, verdict, getattr(span, "trace_id", None))
    for memory in (before, records):
        if len(memory) > 100:
            del memory[next(iter(memory))]
    _tell(hass, user_input, text, verdict, span, running)


def _tell(hass, user_input, text, verdict, span, running, answered_by="assistant", about=None):
    """Tell the lamp and Sentry."""
    options = running.options
    event = {"looked": verdict.looked, "said": verdict.said, "devices": list(verdict.devices), "made_up": verdict.made_up,
             "says_it_looked": verdict.says_it_looked, "answered_by": answered_by, "agent_id": user_input.agent_id,
             "conversation_id": user_input.conversation_id, "read_again": options["read_again"]}
    if span is not None:  # Sentry is on
        event["trace_id"] = getattr(span, "trace_id", None)
        facts = {"house.said": verdict.said or "nothing"} if options["send_text"] else {}
        if about:
            facts["house.asked_about_trace"] = about
        running.tracing.answer(span, text, **facts, **{
            "house.read": verdict.looked is True, "house.unverified": verdict.looked is False,
            "house.made_up": verdict.made_up is not None, "house.says_it_looked": verdict.says_it_looked is True,
            "house.answered_by": answered_by, "house.read_again": options["read_again"]})
    hass.bus.async_fire(EVENT_ANSWER, event)
