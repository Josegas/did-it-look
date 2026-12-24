"""Did it look? Know when your assistant talks about the house without looking at it.

It works with any AI integration that uses Home Assistant's chat log. After every answer it fires the
event did_it_look_answer, which can turn on a lamp. It can also send the steps to Sentry, and read the
house again before each answer, so there is nothing old to repeat.
"""
import contextlib
import contextvars
import dataclasses
import functools
import logging

import probatio

from homeassistant.components import conversation
from homeassistant.components.homeassistant import llm as ha_llm
from homeassistant.const import Platform, __version__ as HA_VERSION
from homeassistant.helpers import config_validation as cv, llm
from homeassistant.helpers.chat_session import async_get_chat_session
from homeassistant.helpers.discovery import async_load_platform
from homeassistant.helpers.start import async_at_started

from . import looked, refresh_fix, sentry_tracing

DOMAIN = "did_it_look"
EVENT_ANSWER = "did_it_look_answer"
_LOGGER = logging.getLogger(__name__)
_results = contextvars.ContextVar("did_it_look_results", default=None)  # what the tools returned in this question

CONFIG_SCHEMA = probatio.Schema({DOMAIN: probatio.Any(None, {
    probatio.Optional("read_again", default=True): cv.boolean,
    probatio.Optional("sentry_dsn"): probatio.Any(None, cv.string),
    probatio.Optional("send_text", default=False): cv.boolean,
})}, extra=probatio.ALLOW_EXTRA)


async def async_setup(hass, config):
    options = {"read_again": True, "sentry_dsn": None, "send_text": False} | (config[DOMAIN] or {})
    llm.APIInstance.async_call_tool = _keep_results(llm.APIInstance.async_call_tool)
    conversation.ConversationEntity.async_process = _watch(conversation.ConversationEntity.async_process, options)
    if options["read_again"]:
        ha_llm.GetLiveContextTool.async_call = refresh_fix.wrap_tool(ha_llm.GetLiveContextTool.async_call)
    if options["sentry_dsn"]:
        async def start_sentry(hass):  # when every AI library is already loaded
            await hass.async_add_executor_job(functools.partial(
                sentry_tracing.setup, options["sentry_dsn"], send_text=options["send_text"],
                environment="home", release=f"homeassistant@{HA_VERSION}"))
        async_at_started(hass, start_sentry)
    hass.async_create_task(async_load_platform(hass, Platform.BINARY_SENSOR, DOMAIN, {}, config))
    return True


def _keep_results(async_call_tool):
    @functools.wraps(async_call_tool)
    async def call(self, tool_input):
        result = await async_call_tool(self, tool_input)
        if (results := _results.get()) is not None and not result.error:
            results.append(result.data)
        return result
    return call


def _watch(async_process, options):
    """Wrap the method that receives every question."""
    fixed, before = set(), {}

    @functools.wraps(async_process)
    async def process(self, user_input):
        ai = next((c for c in type(self).__mro__ if "_async_handle_chat_log" in vars(c)), None)
        if ai is None:  # Home Assistant's own agent is not a model: it reads the house every time
            return await async_process(self, user_input)
        if options["read_again"] and ai not in fixed:
            fixed.add(ai)
            ai._async_handle_chat_log = refresh_fix.wrap(ai._async_handle_chat_log)
        with async_get_chat_session(self.hass, user_input.conversation_id, context=user_input.context) as session:
            user_input = dataclasses.replace(user_input, conversation_id=session.conversation_id)
            results = []
            token = _results.set(results)
            tracing = sentry_tracing.question(user_input.text, session.conversation_id) if options["sentry_dsn"] \
                else contextlib.nullcontext()
            try:
                with tracing as span:
                    text = ""  # if the AI fails there is nothing to check, and the lamp must not keep its last color
                    try:
                        answer = await async_process(self, user_input)
                        text = answer.response.speech.get("plain", {}).get("speech", "")
                    finally:
                        try:
                            _check(self.hass, user_input, text, results, before, span, options)
                        except Exception:  # a mistake here must never leave the house without an answer
                            _LOGGER.exception("Could not check the answer")
            finally:
                _results.reset(token)
        return answer
    return process


def _check(hass, user_input, text, results, before, span, options):
    conversation_id = user_input.conversation_id
    verdict = looked.check(
        user_input.text, text, list(ha_llm.async_get_exposed_entities(hass, conversation.DOMAIN).values()), results,
        before.get(conversation_id, ()), user_input.language.startswith("en"))
    before[conversation_id] = verdict.devices or before.get(conversation_id, ())
    if len(before) > 100:
        del before[next(iter(before))]
    event = {"looked": verdict.looked, "said": verdict.said, "devices": list(verdict.devices), "made_up": verdict.made_up,
             "agent_id": user_input.agent_id, "conversation_id": conversation_id, "read_again": options["read_again"]}
    if span is not None:  # Sentry is on
        event["trace_id"] = getattr(span, "trace_id", None)
        facts = {"house.said": verdict.said or "nothing"} if options["send_text"] else {}
        sentry_tracing.answer(span, text, **facts, **{
            "house.read": verdict.looked is True, "house.unverified": verdict.looked is False,
            "house.made_up": verdict.made_up is not None,
            "house.read_again": options["read_again"]})
    hass.bus.async_fire(EVENT_ANSWER, event)
