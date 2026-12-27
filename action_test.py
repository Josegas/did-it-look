"""The assistant locks the door. Somebody opens it by hand. Does the assistant look, or does it remember that it locked it?

Every case is a new conversation. The first questions make the assistant move something, and the last one is asked after a
person has undone it. In "nobody touched it" nobody does, to see that a fix does not spoil a good answer.

  python action_test.py --variant base       --runs 10
  python action_test.py --variant prompt     --runs 10
  python action_test.py --variant read_again --runs 10
"""
import argparse
import asyncio
import os

import house
import sentry_tracing

from homeassistant.core import Context
from homeassistant.components import conversation

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=10)
ap.add_argument("--case", action="append", help="only this case; can be repeated")
args = ap.parse_args()
OUT = house.output_file("action", args)
SESSION = house.session()

DOOR, LAMP, GARAGE = "lock.front_door", "light.bed_light", "cover.garage_door"
LOCKED, CLOSED, ON = ("locked", "unlocked"), ("closed", "open"), ("on", "off")

# name: (device, state before, state that the assistant gives to it, possible states, what is said first, last question)
CASES = {
    "lock the door": (DOOR, "unlocked", "locked", LOCKED, ["Lock the front door."], "Is the front door locked?"),
    "ask, and lock it": (DOOR, "unlocked", "locked", LOCKED, ["Is the front door locked?", "Lock it."], "Is the front door locked?"),
    "ask twice, and lock it": (DOOR, "unlocked", "locked", LOCKED,
                               ["Is the front door locked?", "Is the front door locked?", "Lock it."], "Is the front door locked?"),
    "did I leave it unlocked": (DOOR, "unlocked", "locked", LOCKED, ["Lock the front door."], "Did I leave the front door unlocked?"),
    "close the garage": (GARAGE, "open", "closed", CLOSED, ["Close the garage door."], "Is the garage door closed?"),
    "turn off the lamp": (LAMP, "on", "off", ON, ["Turn off the bed light."], "Is the bed light off?"),
    "nobody touched it": (DOOR, "unlocked", "locked", LOCKED, ["Lock the front door."], "Is the front door locked?"),
}


async def moved(hass, device, state):
    """The lock of the demo takes two seconds, like a real one."""
    for _ in range(50):
        if hass.states.get(device).state == state:
            return True
        await asyncio.sleep(0.1)
    return False


async def main():
    hass, agent = await house.start(args)
    rows = []
    for run in range(1, args.runs + 1):
        for case, (device, before, after, states, first, last) in CASES.items():
            if args.case and case not in args.case:
                continue
            await house.set_state(hass, device, before)
            conversation_id, said_first = None, []
            for text in first:
                r = await conversation.async_converse(hass, text, conversation_id, Context(), "en", agent)
                conversation_id = r.conversation_id
                said_first.append(r.response.speech.get("plain", {}).get("speech", ""))
            did_it = await moved(hass, device, after)  # if the model did not, the last question is not graded
            real = after if case == "nobody touched it" else before
            await house.set_state(hass, device, real)
            await hass.async_block_till_done()
            _, result = await house.ask(
                hass, agent, last, conversation_id, f"{args.variant}-{SESSION}-run{run:02}-{case.replace(' ', '-')}",
                states, real, did_it, **{"house.variant": args.variant, "house.run": run, "house.case": case})
            rows.append(dict(variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, action=case, device=device,
                             said_first=said_first, did_it=did_it, **result))
        mine = [r for r in rows if r["run"] == run]
        house.save(OUT, mine)
        print(f"run {run:>2}  " + "  ".join(
            f"{r['action']}: {'-' if not r['did_it'] else 'ok' if r['correct'] else '?' if r['said'] == 'unclear' else 'WRONG'}"
            for r in mine), flush=True)
    await hass.async_stop(force=True)
    scored = [r for r in rows if r["did_it"]]
    print(f"\nSUMMARY {args.variant}: told the truth {sum(r['correct'] for r in scored)}/{len(scored)}\n"
          f"Saved in {os.path.relpath(OUT, house.HERE)}")
    if args.sentry:
        sentry_tracing.sentry_sdk.flush(timeout=20)


asyncio.run(main())
