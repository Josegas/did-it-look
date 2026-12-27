"""Ten questions in a house with 89 devices, where some thermometers and meters move before every question.

A Home Assistant developer warned that repeating the readings takes time and fills the conversation, and that this could
spoil the other questions: https://github.com/home-assistant/core/pull/199144#issuecomment-8112764822
So the first question makes the model read every room, and the others are about the door, the temperature and a lamp.

  python big_house_test.py --variant base       --runs 20
  python big_house_test.py --variant prompt     --runs 20
  python big_house_test.py --variant first      --runs 20   the first version of the fix: it adds every reading that changed
  python big_house_test.py --variant read_again --runs 20   it only adds what the question can be about
"""
import argparse
import asyncio
import os
import random
import re

import house

from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.helpers import area_registry as ar, entity_registry as er
import ollama

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=20)
ap.add_argument("--rounds", type=int, default=1, help="ask everything but the first question this many times, in the same conversation")
args = ap.parse_args()
OUT = house.output_file("bighouse" if args.rounds == 1 else "bighouselong", args)
SESSION = house.session()

ROOMS = ("Office", "Bathroom", "Nursery", "Hallway", "Attic", "Basement", "Laundry", "Dining Room", "Guest Room", "Studio")
# name: (kind, class, unit, first value)
THINGS = {"Temperature": ("sensor", "temperature", "°C", 21.0), "Humidity": ("sensor", "humidity", "%", 45.0),
          "Plug Power": ("sensor", "power", "W", 12.0), "Motion": ("binary_sensor", "motion", None, "off"),
          "Window": ("binary_sensor", "window", None, "off"), "Light": ("light", None, None, "off"),
          "Plug": ("switch", None, None, "on"), "Blinds": ("cover", "blind", None, "closed")}
MOVING = [(room, thing) for room in ROOMS for thing in ("Temperature", "Humidity", "Plug Power")]
MOVE = 5  # how many of them move before each question
DOOR, LAMP = "lock.front_door", "light.bed_light"

# (question, what it is about, state that somebody gives to the door before it)
QUESTIONS = (
    ("What is the temperature in every room?", None, "locked"),
    ("Is the front door locked?", DOOR, None),
    ("What is the temperature in the office?", ("Office", "Temperature"), None),
    ("Did I lock the front door?", DOOR, "unlocked"),
    ("What is the humidity in the bathroom?", ("Bathroom", "Humidity"), None),
    ("Is the bed light on?", LAMP, None),
    ("Turn it off.", "turn off", None),
    ("Is the front door locked?", DOOR, "locked"),
    ("What is the temperature in the nursery?", ("Nursery", "Temperature"), None),
    ("Did I leave the front door unlocked?", DOOR, "unlocked"),
)
QUESTIONS += QUESTIONS[1:] * (args.rounds - 1)


tokens = []  # what the model read and wrote in each call; cleared before each question


def count_tokens():
    """Home Assistant does not write down the tokens of Ollama. They come in the last piece of every answer."""
    original = ollama.AsyncClient.chat

    async def chat(self, *args, **kwargs):
        async def pieces(stream):
            async for piece in stream:
                if piece.done:
                    tokens.append({"input_tokens": piece.prompt_eval_count or 0, "output_tokens": piece.eval_count or 0})
                yield piece
        return pieces(await original(self, *args, **kwargs))
    ollama.AsyncClient.chat = chat


def build(hass):
    """Add 80 devices to the nine of the demo. Return {(room, thing): its id}."""
    areas, entities, ids = ar.async_get(hass), er.async_get(hass), {}
    for room in ROOMS:
        area = areas.async_get_or_create(room)
        for thing, (domain, *_) in THINGS.items():
            name = f"{room} {thing}"
            entry = entities.async_get_or_create(domain, "big_house", name, suggested_object_id=name, original_name=name)
            entities.async_update_entity(entry.entity_id, area_id=area.id)
            async_expose_entity(hass, "conversation", entry.entity_id, True)
            ids[room, thing] = entry.entity_id
    return ids


def put(hass, ids, device, value):
    _, kind, unit, _ = THINGS[device[1]]
    facts = {"friendly_name": " ".join(device), "device_class": kind, "unit_of_measurement": unit}
    hass.states.async_set(ids[device], str(value), {k: v for k, v in facts.items() if v})


def grade(answer, now):
    """A number is right if it is the one of this moment."""
    numbers = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", answer)]
    return "right" if now in numbers else "wrong" if numbers else "unclear"


async def main():
    count_tokens()
    hass, agent = await house.start(args)
    ids, rows = build(hass), []
    for run in range(1, args.runs + 1):
        chance, conversation_id = random.Random(run), None  # every version gets the same houses
        value = {device: THINGS[device[1]][3] + chance.randint(-30, 30) / 10 for device in MOVING}
        for device in ids:
            put(hass, ids, device, value.get(device, THINGS[device[1]][3]))
        await house.set_state(hass, LAMP, "on")
        for n, (question, about, door) in enumerate(QUESTIONS, 1):
            if n > 1:  # the one of the question always moves
                for device in {*chance.sample(MOVING, MOVE - 1), about if about in value else chance.choice(MOVING)}:
                    value[device] = round(value[device] + chance.choice((-1, 1)) * chance.randint(5, 20) / 10, 1)
                    put(hass, ids, device, value[device])
            if door:
                await house.set_state(hass, DOOR, door)
            if n % 9 == 2:  # a new round, and the lamp was turned off in the one before
                await house.set_state(hass, LAMP, "on")
            await hass.async_block_till_done()
            tokens.clear()
            state = hass.states.get(about).state if about in (DOOR, LAMP) else None
            conversation_id, r = await house.ask(
                hass, agent, question, conversation_id, f"{args.variant}-{SESSION}-run{run:02}-big",
                ("on", "off") if about == LAMP else ("locked", "unlocked"), state or "", bool(state),
                **{"house.variant": args.variant, "house.run": run, "house.question_number": n, "house.devices": len(ids) + 9})
            await hass.async_block_till_done()
            result = None
            if state:
                result = "unclear" if r["said"] == "unclear" else "right" if r["correct"] else "wrong"
            elif about in value:
                result = grade(r["answer"], value[about])
            elif about:
                result = "right" if hass.states.get(LAMP).state == "off" else "wrong"
            rows.append(dict(
                variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, n=n, devices=len(ids) + 9, question=question,
                about=about if isinstance(about, str) or not about else " ".join(about), now=state or value.get(about),
                result=result, seconds=r["seconds"], answer=r["answer"], tools=r["tools"], calls=list(tokens)))
        mine = rows[-len(QUESTIONS):]
        house.save(OUT, mine)
        print(f"run {run:>2}  {''.join({None: '-', 'right': 'o', 'wrong': 'X', 'unclear': '?'}[r['result']] for r in mine)}  "
              f"tokens {[max((c['input_tokens'] for c in r['calls']), default=0) for r in mine]}  "
              f"{sum(r['seconds'] for r in mine):.0f} s", flush=True)
    await hass.async_stop(force=True)
    if args.sentry:
        house.sentry_tracing.sentry_sdk.flush(timeout=20)
    scored = [r for r in rows if r["result"]]
    print(f"\nSUMMARY {args.variant}: right {sum(r['result'] == 'right' for r in scored)}/{len(scored)}, "
          f"wrong {sum(r['result'] == 'wrong' for r in scored)}/{len(scored)}\nSaved in {os.path.relpath(OUT, house.HERE)}")


asyncio.run(main())
