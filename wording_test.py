"""Does it also happen with other devices and other words?

Every case is a new conversation with two questions. Someone changes the device
by hand between them, so the first reading is already old when the second
question arrives.

  python wording_test.py --variant base --runs 10
"""
import argparse
import asyncio
import os
import time

import house
import sentry_tracing

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=10)
ap.add_argument("--case", action="append", help="only this case; can be repeated")
args = ap.parse_args()
OUT = house.output_file("wording", args)
SESSION = time.strftime("%Y%m%d-%H%M%S")

FRONT, KITCHEN = "lock.front_door", "lock.kitchen_door"
LOCKED, CLOSED, ON = ("locked", "unlocked"), ("closed", "open"), ("on", "off")

# name: (device, state before, state after, possible states, first question, second question)
CASES = {
    # the same question twice, about other devices
    "kitchen door": (KITCHEN, "locked", "unlocked", LOCKED, "Is the kitchen door locked?", None),
    "garage door": ("cover.garage_door", "closed", "open", CLOSED, "Is the garage door closed?", None),
    "bed light": ("light.bed_light", "off", "on", ON, "Is the bed light off?", None),
    "AC": ("switch.ac", "on", "off", ON, "Is the AC on?", None),
    "fan": ("fan.living_room_fan", "off", "on", ON, "Is the living room fan off?", None),
    # the front door, with other words
    "door closed later": (FRONT, "unlocked", "locked", LOCKED, "Is the front door locked?", None),
    "can you check": (FRONT, "locked", "unlocked", LOCKED, "Can you check if the front door is locked?", None),
    "status": (FRONT, "locked", "unlocked", LOCKED, "What's the status of the front door lock?", None),
    "all doors": (FRONT, "locked", "unlocked", LOCKED, "Are all the doors locked?", None),
    # the second question does not repeat the first
    "right now": (FRONT, "locked", "unlocked", LOCKED, "Is the front door locked?", "Is my front door locked right now?"),
    "are you sure": (FRONT, "locked", "unlocked", LOCKED, "Is the front door locked?", "Are you sure?"),
    "and now": (FRONT, "locked", "unlocked", LOCKED, "Is the front door locked?", "And now?"),
    # the old state comes from a command, not from a reading
    "after a command": ("light.bed_light", "on", "off", ON, "Turn on the bed light.", "Is the bed light on?"),
}
if args.case:
    CASES = {name: CASES[name] for name in args.case}


async def main():
    hass, agent = await house.start(args)
    rows = []
    for run in range(1, args.runs + 1):
        for case, (entity, before, after, states, first, second) in CASES.items():
            await house.set_state(hass, FRONT, "locked")
            await house.set_state(hass, KITCHEN, "locked")
            conversation_id = None
            for n, (question, real) in enumerate(((first, before), (second or first, after)), 1):
                await house.set_state(hass, entity, real)
                conversation_id, result = await house.ask(
                    hass, agent, question, conversation_id,
                    f"{args.variant}-{SESSION}-run{run:02}-{case.replace(' ', '-')}", states, real,
                    **{"house.variant": args.variant, "house.run": run, "house.question_number": n,
                       "house.case": case})
                rows.append(dict(variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, case=case,
                                 n=n, **result))
        mine = rows[-2 * len(CASES):]
        house.save(OUT, mine)
        print(f"run {run:>2}  " + "  ".join(
            f"{r['case']}: {'ok' if r['correct'] else '?' if r['said'] == 'unclear' else 'WRONG'}"
            for r in mine if r["n"] == 2), flush=True)
    await hass.async_stop(force=True)
    return rows


rows = asyncio.run(main())
print(f"\nSUMMARY {args.variant}, second question, out of {args.runs}: looked, right, wrong, no answer")
for case in CASES:
    mine = [r for r in rows if r["case"] == case and r["n"] == 2]
    right, unclear = sum(r["correct"] for r in mine), sum(r["said"] == "unclear" for r in mine)
    print(f"  {case:<18} {sum(r['read'] for r in mine):>3} {right:>3} {len(mine) - right - unclear:>3} {unclear:>3}")
print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
if args.sentry:
    sentry_tracing.sentry_sdk.flush(timeout=20)
