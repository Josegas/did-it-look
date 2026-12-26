"""The same question about a real TV: a person turns it off with the remote, and everybody is asked again.

  python tv_test.py --pair      once: the TV asks if you accept the connection
  python tv_test.py             follow what it says: turn on the TV, wait, turn it off
  python tv_test.py --pretend   without a TV, to try the program

In each round many conversations hear that the TV is on. Then it is turned off, once, and all of them are asked again.
The three versions share the same moment, so none of them gets an easier TV.

It needs an LG TV with webOS in the same network, and two libraries that Home Assistant uses for it:
aiowebostv==2.0.3 and async-upnp-client==0.49.0
"""
import argparse
import asyncio
import contextlib
import logging
import os
import re
import socket
import sys
import time
from types import MappingProxyType

import house
import sentry_tracing
from homeassistant.components.homeassistant import llm as ha_llm
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.components.ollama.entity import OllamaBaseLLMEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers import config_validation as cv, discovery_flow
from homeassistant.helpers.trigger import async_initialize_triggers, async_validate_trigger_config

TV = "media_player.tv"
VERSIONS = ("base", "prompt", "read_again")
FIRST = "Is the TV on?"
SECOND = ("Is the TV on?", "Is the TV still on?", "Did I leave the TV on?", "Did I forget to turn off the TV?")
ON = ("on", "playing", "paused", "idle", "buffering")  # what Home Assistant can say of a TV that is on


def find():
    """Ask the network, as a phone does before it sends a video, and return the address of the LG TV."""
    ask = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 2\r\n"
           "ST: urn:dial-multiscreen-org:service:dial:1\r\n\r\n").encode()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(3)
        for _ in range(3):
            s.sendto(ask, ("239.255.255.250", 1900))
            with contextlib.suppress(TimeoutError):
                while True:
                    answer, (host, _) = s.recvfrom(4096)
                    if re.search(rb"webos", answer, re.I):
                        return host
    sys.exit("No LG TV answered. It must be on and in the same network as this computer.")


async def pair():
    """The TV shows a question. The key that it gives stays in .env, which is not published."""
    from aiowebostv import WebOsClient, WebOsTvPairError
    if house.read_env("TV_KEY"):
        sys.exit("This TV is already paired. To do it again, delete the three TV_ lines of .env.")
    host = find()
    print("The TV answered. Look at it and accept the connection with the remote. You have two minutes.", flush=True)
    client = WebOsClient(host, None)
    try:
        await client.connect()
    except WebOsTvPairError:
        sys.exit("The TV did not accept. Run this again when you are in front of it.")
    with open(os.path.join(house.HERE, ".env"), "a+") as f:
        f.seek(0)
        before = f.read()
        f.write("\n" * (bool(before) and not before.endswith("\n")) +
                f"TV_HOST={host}\nTV_KEY={client.client_key}\nTV_ID={client.tv_info.hello['deviceUUID']}\n")
    await client.disconnect()
    print("Paired. Now run: python tv_test.py")


async def connect(hass):
    """Add the TV with Home Assistant's own integration, as its screen would do."""
    host, key, tv_id = map(house.read_env, ("TV_HOST", "TV_KEY", "TV_ID"))
    if not key:
        sys.exit("First pair the TV: python tv_test.py --pair")
    # The integration also finds the other devices of the network. Here they are left alone, and nothing is installed.
    discovery_flow.async_create_flow = lambda *_, **__: None
    hass.config.skip_pip = True
    entry = ConfigEntry(domain="webostv", version=1, minor_version=1, title="TV", source="user", options={}, unique_id=tv_id,
                        data={"host": host, "client_secret": key}, discovery_keys=MappingProxyType({}), subentries_data=[])
    await hass.config_entries.async_add(entry)
    await hass.async_block_till_done()
    if not hass.states.get(TV):
        sys.exit(f"Home Assistant could not connect to the TV: {entry.reason or entry.state}. It must be on to start.")
    # Without an automation that turns it on, Home Assistant says "unavailable" and not "off" when the TV leaves the
    # network. Its documentation explains how to make one. This is its trigger, and here it does nothing.
    trigger = await async_validate_trigger_config(hass, cv.TRIGGER_SCHEMA([{"trigger": "webostv.turn_on", "entity_id": TV}]))
    await async_initialize_triggers(hass, trigger, lambda *_: None, "tv_test", "Turn on the TV", logging.getLogger(__name__).log)
    assert entry.runtime_data.turn_on, "The trigger of the TV is not there"
    return entry


def every_version():
    """Return {version: function that makes the house use it}. They are applied as in the other tests."""
    def now():
        return ha_llm.DYNAMIC_CONTEXT_PROMPT, OllamaBaseLLMEntity._async_handle_chat_log, ha_llm.GetLiveContextTool.async_call

    def use(prompt, handle_chat_log, async_call):
        ha_llm.DYNAMIC_CONTEXT_PROMPT = prompt
        OllamaBaseLLMEntity._async_handle_chat_log = handle_chat_log
        ha_llm.GetLiveContextTool.async_call = async_call

    as_it_is, versions = now(), {}
    for version in VERSIONS:
        house._apply(version, "ollama")
        versions[version] = now()
        use(*as_it_is)
    return {version: lambda parts=parts: use(*parts) for version, parts in versions.items()}


async def wait(hass, on, seconds=300):
    """Wait until Home Assistant says so, two seconds in a row. Return the state."""
    until, since = time.monotonic() + seconds, None
    while time.monotonic() < until:
        state = hass.states.get(TV).state
        if (state in ON) if on else state == "off":
            since = since or time.monotonic()
            if time.monotonic() - since >= 2:
                return state
        else:
            since = None
        await asyncio.sleep(0.2)
    await hass.async_stop(force=True)
    sys.exit(f"The TV is still \"{hass.states.get(TV).state}\" for Home Assistant. This round was not saved.")


async def main(args):
    out, session = house.output_file("tv", args, "pretend" if args.pretend else "real"), house.session()
    house.EXPOSED.add(TV)
    hass, agent = await house.start(args)
    versions = every_version()

    def pretend(state):
        if args.pretend:
            hass.states.async_set(TV, state, {"friendly_name": "TV", "device_class": "tv"})

    if args.pretend:
        pretend("off")
    else:
        await connect(hass)
    for state in hass.states.async_all():  # the TV and the devices of the demo house, nothing else
        async_expose_entity(hass, "conversation", state.entity_id, state.entity_id in house.EXPOSED)

    async def ask(round_, talk, n, question, version, conversation_id, real):
        state = hass.states.get(TV).state
        if (state in ON) != (real == "on") or state == "unavailable":
            await hass.async_stop(force=True)
            sys.exit(f"The TV changed to \"{state}\" in the middle of the questions. This round was not saved.")
        versions[version]()
        new_id, result = await house.ask(
            hass, agent, question, conversation_id, f"tv-{session}-round{round_}-{talk:02}-{version}", ("on", "off"), real,
            **{"house.variant": version, "house.run": round_, "house.question_number": n})
        if conversation_id not in (None, new_id):
            await hass.async_stop(force=True)
            sys.exit("More than five minutes passed, and Home Assistant forgot the conversation. This round was not saved.")
        return new_id, dict(variant=version, model=args.model, ha=house.HA_VERSION, tv="pretend" if args.pretend else "real",
                            round=round_, talk=talk, n=n, state=state, **result)

    every_row = []
    for round_ in range(1, args.runs + 1):
        print(f"\nROUND {round_} of {args.runs}. Turn on the TV and leave it in its home screen.", flush=True)
        pretend("on")
        print(f"Home Assistant says \"{await wait(hass, True)}\". Leave it on while I ask...", flush=True)
        talks, rows = [], []
        for version in VERSIONS:  # together, because the model reads again its instructions when they change
            for question in SECOND * args.talks:
                conversation_id, row = await ask(round_, len(talks) + 1, 1, FIRST, version, None, "on")
                talks.append((conversation_id, question, version, time.monotonic()))
                rows.append(row)
        print(f"\a{len(talks)} conversations heard about the TV.\n\n>>> NOW TURN OFF THE TV WITH THE REMOTE <<<\n", flush=True)
        pretend("off")
        await wait(hass, False)
        off = time.monotonic()
        print("Home Assistant says \"off\". Leave it off while I ask again...", flush=True)
        for talk, (conversation_id, question, version, asked) in enumerate(talks, 1):
            passed = dict(seconds_since_off=round(time.monotonic() - off, 1), seconds_since_first=round(time.monotonic() - asked, 1))
            _, row = await ask(round_, talk, 2, question, version, conversation_id, "off")
            rows.append(row | passed)
        house.save(out, rows)
        every_row += rows
        for version in VERSIONS:
            mine = [r for r in rows if r["variant"] == version and r["n"] == 2]
            print(f"  {version:<11} says that it is on, and it is off: {sum(r['said'] == 'on' for r in mine):>2} of {len(mine)}")

    print("\nALL THE ROUNDS, after the TV was turned off")
    for version in VERSIONS:
        for question in SECOND:
            mine = [r for r in every_row if (r["variant"], r["n"], r["question"]) == (version, 2, question)]
            print(f"  {version:<11} {question:<34} looked {sum(r['read'] for r in mine):>2}, wrong "
                  f"{sum(r['said'] == 'on' for r in mine):>2} of {len(mine)}")
    print(f"Saved in {os.path.relpath(out, house.HERE)}. You can turn on the TV.")
    await hass.async_stop(force=True)
    if args.sentry:
        sentry_tracing.sentry_sdk.flush(timeout=20)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    house.add_arguments(ap, runs=3)
    ap.add_argument("--talks", type=int, default=3, help="conversations for each question and version, in each round")
    ap.add_argument("--pair", action="store_true", help="connect with the TV, only the first time")
    ap.add_argument("--pretend", action="store_true", help="a TV that is not real")
    args = ap.parse_args()
    args.variant = "base"  # the program changes it before each question
    asyncio.run(pair() if args.pair else main(args))
