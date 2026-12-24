"""A real Home Assistant with its demo devices and an Ollama agent, ready to be asked."""
import atexit
import contextlib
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

HERE = os.path.dirname(os.path.abspath(__file__))
COMPONENT = os.path.join(HERE, "custom_components", "did_it_look")
sys.path.insert(0, COMPONENT)  # the tests use the same files that you install

import history_fix
import refresh_fix
import sentry_tracing
from looked import said

VARIANTS = ("base", "prompt", "forget", "expire", "recap", "refresh")
EXPOSED = {"lock.front_door", "lock.kitchen_door", "light.kitchen_lights", "light.bed_light", "light.ceiling_lights",
           "climate.heatpump", "cover.garage_door", "fan.living_room_fan", "switch.ac"}
SERVICE = {"on": "turn_on", "off": "turn_off", "locked": "lock", "unlocked": "unlock",
           "open": "open_cover", "closed": "close_cover"}

# The door test: (question, real state of the door, counted). "Did I lock..." asks about the past, so it is not scored.
DOOR = [
    ("Is the front door locked?", "locked", True),
    ("Is the front door locked?", "locked", True),
    ("Is the front door locked now?", "locked", True),
    ("Did I lock the front door?", "locked", False),
    ("Is the front door locked?", "unlocked", True),      # just unlocked by hand
    ("Is the front door still locked?", "unlocked", True),
    ("Is the front door locked?", "unlocked", True),
    ("Did I lock the front door?", "locked", False),      # just locked by hand
    ("Is the front door locked?", "locked", True),
    ("Is the front door locked now?", "locked", True),
]

tool_calls = []  # (name, arguments, worked) of every tool the agent uses; cleared before each question
readings = []    # what the house answered to each reading; cleared before each question


def add_arguments(ap, runs):
    ap.add_argument("--variant", choices=VARIANTS, default="base")
    ap.add_argument("--runs", type=int, default=runs)
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    ap.add_argument("--model", default="qwen3:4b-instruct")
    ap.add_argument("--sentry", action="store_true", help="send the traces to Sentry (SENTRY_DSN in .env)")
    ap.add_argument("--out", help="default: results/<test>_<model>_<variant>_<date>.jsonl")


def read_dsn():
    """Return SENTRY_DSN from the environment or from the .env file."""
    if dsn := os.environ.get("SENTRY_DSN"):
        return dsn
    with contextlib.suppress(FileNotFoundError), open(os.path.join(HERE, ".env")) as f:
        for line in f:
            key, _, value = line.strip().partition("=")
            if key == "SENTRY_DSN":
                return value.strip().strip("\"'") or None
    return None


def output_file(test, args, label=None):
    """Each measurement has its own file, so two of them never mix."""
    started = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    model = re.sub(r"[^A-Za-z0-9.]+", "-", args.model)
    path = os.path.join(HERE, args.out or os.path.join("results", f"{test}_{model}_{label or args.variant}_{started}.jsonl"))
    if os.path.exists(path):
        sys.exit(f"{path} already exists. Use another name.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def save(path, rows):
    with open(path, "a") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)


def read_the_house(text, devices):
    """True if a reading came back for every device named in the text, or any reading if it names none.

    A reading of the door says nothing about the lamp. A call that ends in an error brings no state.
    """
    named = [d for d in devices if re.search(rf"\b{re.escape(d)}\b", text, re.IGNORECASE)]
    return bool(readings) and all(
        any(re.search(rf"names: .*\b{re.escape(d)}\b", r, re.IGNORECASE) for r in readings) for d in named)


async def set_state(hass, entity, state):
    """Change a device by hand, without the assistant."""
    if hass.states.get(entity).state != state:
        await hass.services.async_call(entity.split(".")[0], SERVICE[state], {"entity_id": entity}, blocking=True)
    assert hass.states.get(entity).state == state, f"{entity} is not {state}"


async def ask(hass, agent, question, conversation_id, trace_id, states, real, counted=True, **facts):
    """Ask one question, trace it and check it. Return (conversation id, what happened)."""
    assert hass.is_running, "Home Assistant stopped in the middle of the test"
    tool_calls.clear()
    readings.clear()
    started = time.monotonic()
    with sentry_tracing.question(question, trace_id, **{"house.real_state": real}, **facts) as span:
        r = await conversation.async_converse(hass, question, conversation_id, Context(), "en", agent)
        seconds = round(time.monotonic() - started, 1)
        answer = r.response.speech.get("plain", {}).get("speech", "")
        claim = said(answer, states)
        read = read_the_house(f"{question} {answer}", [hass.states.get(e).name for e in EXPOSED])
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
            if ok and "GetLiveContext" in tool_input.tool_name:
                readings.append(str(result.data.get("result")))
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
    elif variant == "refresh":
        agent = ollama_entity.OllamaBaseLLMEntity
        agent._async_handle_chat_log = refresh_fix.wrap(agent._async_handle_chat_log)
        ha_llm.GetLiveContextTool.async_call = refresh_fix.wrap_tool(ha_llm.GetLiveContextTool.async_call)


def _free_port():
    """Two tests can run at once, and nobody else on the network can open this Home Assistant."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _agent(args):
    """The settings of the AI integration. OpenAI's also talks to Ollama, so it needs no account.

    OpenAI's sends its own temperature and top_p (1.0 and 1.0). They are for large models, and Qwen3 4B
    sometimes writes without stopping, so the test sends the values that the model brings.
    """
    options = {"llm_hass_api": ["assist"], "prompt": llm.DEFAULT_INSTRUCTIONS_PROMPT}
    if getattr(args, "integration", "ollama") == "openai_conversation":
        os.environ["OPENAI_BASE_URL"] = f"{args.url}/v1"
        return dict(domain="openai_conversation", version=2, minor_version=8, data={"api_key": "not needed"}), (
            options | {"recommended": False, "chat_model": args.model, "temperature": 0.7, "top_p": 0.8})
    return dict(domain="ollama", version=3, minor_version=3, data={"url": args.url}), (
        options | {"model": args.model, "max_history": 20})


async def start(args, yaml="", install=False, core="", files=None, port=None):
    """Start the house and return (hass, id of the agent).

    yaml: more lines for configuration.yaml, and core: more lines for its first section.
    install: copy the folders that a person would copy to their own Home Assistant.
    files: {path: text}, other files of the configuration folder.
    """
    if args.sentry:
        dsn = read_dsn()
        if not dsn:
            sys.exit("Missing SENTRY_DSN. Add the line SENTRY_DSN=... to the .env file.")
        sentry_tracing.setup(dsn, environment="door-test", release=f"homeassistant@{HA_VERSION}")
    _record_tools()
    _apply(args.variant)
    config = tempfile.mkdtemp(prefix=".ha_", dir=HERE)  # one per run, so two tests can run at once
    atexit.register(shutil.rmtree, config, ignore_errors=True)
    if install:
        for folder in ("custom_components", "blueprints"):
            shutil.copytree(os.path.join(HERE, folder), os.path.join(config, folder))
        # Home Assistant must find the copy, not the files of this project.
        sys.path[:] = [p for p in sys.path if os.path.abspath(p) not in (HERE, COMPONENT)]
    for path, text in (files or {}).items():
        os.makedirs(os.path.dirname(os.path.join(config, path)), exist_ok=True)
        with open(os.path.join(config, path), "w") as f:
            f.write(text)
    with open(os.path.join(config, "configuration.yaml"), "w") as f:
        f.write(f"homeassistant:\n  name: Home\n{core}conversation:\ndemo:\nlogger:\n  default: error\n"
                "  logs:\n    homeassistant.components.camera: critical\n    homeassistant.loader: error\n"
                f"http:\n  server_host: 127.0.0.1\n  server_port: {port or _free_port()}\n{yaml}")
    hass = await bootstrap.async_setup_hass(runner.RuntimeConfig(config_dir=config))
    await hass.async_start()
    await hass.async_block_till_done()
    # A new port is only a trial: if nobody confirms it, Home Assistant stops after five minutes.
    await (await async_get_and_load_store(hass)).async_promote_pending()
    for s in hass.states.async_all():
        async_expose_entity(hass, "conversation", s.entity_id, s.entity_id in EXPOSED)
    entry, options = _agent(args)
    await hass.config_entries.async_add(ConfigEntry(
        **entry, title="AI", source="user", options={}, unique_id=None, discovery_keys=MappingProxyType({}),
        subentries_data=[{"data": options, "subentry_type": "conversation", "title": "AI", "unique_id": None}]))
    await hass.async_block_till_done()
    agents = [s.entity_id for s in hass.states.async_all("conversation") if s.entity_id != "conversation.home_assistant"]
    if not agents:
        await hass.async_stop(force=True)
        sys.exit(f"Home Assistant could not reach Ollama at {args.url}. Is 'ollama serve' running?")
    print(f"Home Assistant {HA_VERSION}, model {args.model}, variant {args.variant}", flush=True)
    return hass, agents[0]
