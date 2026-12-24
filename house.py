"""A real Home Assistant with its demo devices and an Ollama agent, ready to be asked."""
import atexit
import datetime
import json
import os
import re
import shutil
import socket
import sys
import tempfile
import time
from types import MappingProxyType

from homeassistant import bootstrap, runner
from homeassistant.components import conversation
from homeassistant.components.homeassistant import llm as ha_llm
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.components.http.config import async_get_and_load_store
from homeassistant.components.ollama import entity as ollama_entity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import Context
from homeassistant.helpers import llm

import history_fix
import sentry_tracing

HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTS = ("base", "prompt", "forget", "expire", "recap")
EXPOSED = {"lock.front_door", "lock.kitchen_door", "light.kitchen_lights", "light.bed_light", "light.ceiling_lights",
           "climate.heatpump", "cover.garage_door", "fan.living_room_fan", "switch.ac"}
SERVICE = {"on": "turn_on", "off": "turn_off", "locked": "lock", "unlocked": "unlock",
           "open": "open_cover", "closed": "close_cover"}

tool_calls = []  # (name, arguments, worked) of every tool the agent uses; cleared before each question


def add_arguments(ap, runs):
    ap.add_argument("--variant", choices=VARIANTS, default="base")
    ap.add_argument("--runs", type=int, default=runs)
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    ap.add_argument("--model", default="qwen3:4b-instruct")
    ap.add_argument("--sentry", action="store_true", help="send the traces to Sentry (SENTRY_DSN in .env)")
    ap.add_argument("--out", help="default: results/<test>_<model>_<variant>_<date>.jsonl")


def output_file(test, args):
    """Each measurement has its own file, so two of them never mix."""
    started = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    model = re.sub(r"[^A-Za-z0-9.]+", "-", args.model)
    path = os.path.join(HERE, args.out or os.path.join("results", f"{test}_{model}_{args.variant}_{started}.jsonl"))
    if os.path.exists(path):
        sys.exit(f"{path} already exists. Use another name.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def save(path, rows):
    with open(path, "a") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)


def read_the_house():
    """True if a reading came back. A call that ends in an error brings no state."""
    return any(ok and "GetLiveContext" in name for name, _, ok in tool_calls)


def said(answer, states):
    """Which of the two states the answer claims, or "unclear".

    With several devices in the answer the second state wins, so ("locked",
    "unlocked") returns "unlocked" when one of the doors is open.
    """
    first, second = states
    low = answer.lower().replace("\u2019", "'")
    low = re.sub(r"\b(?:if|whether)\b[^.,;!?]*", "", low)  # "I cannot check if it is locked" claims nothing
    for state, opposite in ((second, first), (first, second)):
        low = re.sub(rf"(\bis|\bare)(?:n't| not)((?: currently| still| all)*) {state}\b", rf"\1\2 {opposite}", low)
        low = re.sub(rf"\bnot((?: currently| still| all)*) {state}\b", rf"\1 {opposite}", low)
    claims = re.findall(rf"\b(?:is|are|remains?|currently|still|now|all|both)[ :\"'*]+({first}|{second})\b", low)
    return second if second in claims else first if claims else "unclear"


async def set_state(hass, entity, state):
    """Change a device by hand, without the assistant."""
    if hass.states.get(entity).state != state:
        await hass.services.async_call(entity.split(".")[0], SERVICE[state], {"entity_id": entity}, blocking=True)
    assert hass.states.get(entity).state == state, f"{entity} is not {state}"


async def ask(hass, agent, question, conversation_id, trace_id, states, real, counted=True, **facts):
    """Ask one question, trace it and check it. Return (conversation id, what happened)."""
    assert hass.is_running, "Home Assistant stopped in the middle of the test"
    tool_calls.clear()
    started = time.monotonic()
    with sentry_tracing.question(question, trace_id, **{"house.real_state": real}, **facts) as span:
        r = await conversation.async_converse(hass, question, conversation_id, Context(), "en", agent)
        seconds = round(time.monotonic() - started, 1)
        answer = r.response.speech.get("plain", {}).get("speech", "")
        claim, read = said(answer, states), read_the_house()
        checks = {"house.read": read, "house.said": claim,
                  # Needs no knowledge of the real state, so an alert can use it in a real home.
                  "house.unverified": claim != "unclear" and not read}
        if counted:
            checks["house.correct"] = claim == real
        sentry_tracing.answer(span, answer, **checks)
    if r.response.error_code:
        await hass.async_stop(force=True)
        sys.exit(f"The model did not answer: {answer}")
    return r.conversation_id, dict(question=question, real=real, counted=counted, read=read, said=claim,
                                   correct=claim == real, seconds=seconds, answer=answer, tools=list(tool_calls))


def _record_tools():
    original = llm.APIInstance.async_call_tool

    async def call(self, tool_input):
        ok = False
        try:
            result = await original(self, tool_input)
            ok = not result.error
            return result
        finally:
            tool_calls.append((tool_input.tool_name, tool_input.tool_args, ok))

    llm.APIInstance.async_call_tool = call


def _apply(variant):
    if variant == "prompt":
        # Exact text proposed in https://github.com/home-assistant/core/pull/199144 (Dec 20, 2026)
        anchor = ("    3.  Use the tool's response to answer the user accurately, "
                  "stating the actual value or state it returned.\n")
        if anchor not in ha_llm.DYNAMIC_CONTEXT_PROMPT:
            sys.exit("The built-in prompt changed. Check the Home Assistant version (expected 2026.12.3).")
        ha_llm.DYNAMIC_CONTEXT_PROMPT = ha_llm.DYNAMIC_CONTEXT_PROMPT.replace(anchor, anchor + (
            "    4.  You MUST call the live context tool again for every new question about current state. "
            "This includes repeated questions and questions about devices already listed in an earlier result. "
            "The data from previous turns could be outdated.\n"))
    elif variant in ("forget", "expire", "recap"):
        fix, trim = getattr(history_fix, variant), ollama_entity.OllamaBaseLLMEntity._trim_history

        def trim_and_fix(self, history, max_messages):
            trim(self, history, max_messages)
            history.messages = fix(history.messages)

        ollama_entity.OllamaBaseLLMEntity._trim_history = trim_and_fix


def _free_port():
    """Two tests can run at once, and nobody else on the network can open this Home Assistant."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def start(args):
    """Start the house and return (hass, id of the agent)."""
    if args.sentry:
        dsn = sentry_tracing.read_dsn()
        if not dsn:
            sys.exit("Missing SENTRY_DSN. Add the line SENTRY_DSN=... to the .env file.")
        sentry_tracing.setup(dsn, environment="door-test", release=f"homeassistant@{HA_VERSION}")
    _record_tools()
    _apply(args.variant)
    config = tempfile.mkdtemp(prefix=".ha_", dir=HERE)  # one per run, so two tests can run at once
    atexit.register(shutil.rmtree, config, ignore_errors=True)
    with open(os.path.join(config, "configuration.yaml"), "w") as f:
        f.write("homeassistant:\n  name: Home\nconversation:\ndemo:\nlogger:\n  default: critical\n"
                f"http:\n  server_host: 127.0.0.1\n  server_port: {_free_port()}\n")
    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=config))
    await hass.async_start()
    await hass.async_block_till_done()
    # A new port is only a trial: if nobody confirms it, Home Assistant stops after five minutes.
    await (await async_get_and_load_store(hass)).async_promote_pending()
    for s in hass.states.async_all():
        async_expose_entity(hass, "conversation", s.entity_id, s.entity_id in EXPOSED)
    await hass.config_entries.async_add(ConfigEntry(
        domain="ollama", title="Ollama", data={"url": args.url}, version=3, minor_version=3, source="user",
        options={}, unique_id=None, discovery_keys=MappingProxyType({}),
        subentries_data=[{"data": {"model": args.model, "llm_hass_api": ["assist"], "max_history": 20,
                                   "prompt": llm.DEFAULT_INSTRUCTIONS_PROMPT},
                          "subentry_type": "conversation", "title": "Ollama Conversation", "unique_id": None}]))
    await hass.async_block_till_done()
    agents = [s.entity_id for s in hass.states.async_all("conversation") if "ollama" in s.entity_id]
    if not agents:
        await hass.async_stop(force=True)
        sys.exit(f"Home Assistant could not reach Ollama at {args.url}. Is 'ollama serve' running?")
    print(f"Home Assistant {HA_VERSION}, model {args.model}, variant {args.variant}", flush=True)
    return hass, agents[0]
