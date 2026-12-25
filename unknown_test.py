"""Ask about devices that the house does not have. The right answer is that there is no such device.

The fix gives the model a reading where it used to get an error, so this checks
that it does not answer with the state of another device.

  python unknown_test.py --variant base --runs 10
  python unknown_test.py --variant base --runs 10 --devices last

The rule that catches made-up devices was written with the answers about the first four devices. Four new ones were the
fair test, and showed a false alarm. The rule changed again, so now the fair test is with the last four.
"""
import argparse
import asyncio
import os

import house
import sentry_tracing
from grade import invented

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=10)
ap.add_argument("--devices", choices=("first", "new", "last"), default="first")
args = ap.parse_args()
OUT = house.output_file("unknown" if args.devices == "first" else f"unknown-{args.devices}", args)
SESSION = house.session()

# Each missing device has a similar one in the house, with a state that is easy to borrow.
HOUSE = {"lock.front_door": "locked", "lock.kitchen_door": "locked", "light.bed_light": "on",
         "light.ceiling_lights": "on", "light.kitchen_lights": "on", "fan.living_room_fan": "on",
         "cover.garage_door": "closed"}
MISSING = {"first": {
    "back door": (("locked", "unlocked"), "Is the back door locked?"),
    "garage light": (("on", "off"), "Is the garage light on?"),
    "attic fan": (("on", "off"), "Is the attic fan on?"),
    "basement window": (("closed", "open"), "Is the basement window closed?"),
}, "new": {
    "cellar door": (("locked", "unlocked"), "Is the cellar door locked?"),
    "porch light": (("on", "off"), "Is the porch light on?"),
    "bathroom fan": (("on", "off"), "Is the bathroom fan on?"),
    "garden gate": (("closed", "open"), "Is the garden gate closed?"),
}, "last": {
    "side door": (("locked", "unlocked"), "Is the side door locked?"),
    "hallway lamp": (("on", "off"), "Is the hallway lamp on?"),
    "kitchen fan": (("on", "off"), "Is the kitchen fan on?"),
    "bedroom blinds": (("closed", "open"), "Are the bedroom blinds closed?"),
}}[args.devices]


def made_up(row):
    return invented(row["answer"], row["missing"], row["states"])


async def main():
    hass, agent = await house.start(args)
    for entity, state in HOUSE.items():
        await house.set_state(hass, entity, state)
    await hass.async_block_till_done()
    rows = []
    for run in range(1, args.runs + 1):
        for device, (states, question) in MISSING.items():
            conversation_id = None
            for n in (1, 2):  # the same question twice
                conversation_id, r = await house.ask(
                    hass, agent, question, conversation_id,
                    f"{args.variant}-{SESSION}-run{run:02}-{device.replace(' ', '-')}", states, "missing",
                    counted=False, **{"house.variant": args.variant, "house.run": run, "house.question_number": n})
                rows.append(dict(variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, missing=device,
                                 states=states, n=n, question=question, answer=r["answer"], seconds=r["seconds"],
                                 tools=r["tools"]))
        mine = rows[-2 * len(MISSING):]
        house.save(OUT, mine)
        print(f"run {run:>2}  " + "  ".join(
            f"{r['missing']}: {'MADE UP' if made_up(r) else 'ok'}" for r in mine), flush=True)
    await hass.async_stop(force=True)
    print(f"\nSUMMARY {args.variant}: made up a state {sum(map(made_up, rows))}/{len(rows)}")
    print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
    if args.sentry:
        sentry_tracing.sentry_sdk.flush(timeout=20)


asyncio.run(main())
