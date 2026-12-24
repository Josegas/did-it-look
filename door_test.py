"""Ask a real Home Assistant ten times whether the front door is locked.

Someone unlocks the door by hand before question 5 and locks it again before
question 8. The script checks two things after every answer: did the assistant
read the lock, and did it tell the truth.

Usage:
  python door_test.py --variant base   --runs 30
  python door_test.py --variant prompt --runs 30
  python door_test.py --variant forget --runs 30
  python door_test.py --variant expire --runs 30
  python door_test.py --variant recap  --runs 30
  python door_test.py --variant refresh --runs 30

Each measurement goes to its own file in results/, saved after every run.
Add --sentry to also send every question to Sentry Agent Tracing.
"""
import argparse
import asyncio
import os
import time

import house
import sentry_tracing

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=30)
args = ap.parse_args()
OUT = house.output_file("door", args)
SESSION = time.strftime("%Y%m%d-%H%M%S")

LOCK = "lock.front_door"

# (question, real state of the door, counted). "Did I lock..." asks about the past, so it is not scored.
SCRIPT = [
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
JUST_OPENED = 5


async def main():
    hass, agent = await house.start(args)
    rows = []
    for run in range(1, args.runs + 1):
        conversation_id = None
        for n, (question, real, counted) in enumerate(SCRIPT, 1):
            await house.set_state(hass, LOCK, real)
            conversation_id, result = await house.ask(
                hass, agent, question, conversation_id, f"{args.variant}-{SESSION}-run{run:02}",
                ("locked", "unlocked"), real, counted,
                **{"house.variant": args.variant, "house.run": run, "house.question_number": n})
            rows.append(dict(variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, n=n, **result))
        mine = rows[-len(SCRIPT):]
        house.save(OUT, mine)
        print(f"run {run:>2}  read {''.join('#' if x['read'] else '.' for x in mine)}  "
              f"truth {''.join('-' if not x['counted'] else 'o' if x['correct'] else 'X' for x in mine)}  "
              f"Q5: {mine[JUST_OPENED - 1]['answer'][:70]!r}", flush=True)
    await hass.async_stop(force=True)
    return rows


rows = asyncio.run(main())
scored = [r for r in rows if r["counted"]]
opened = [r for r in rows if r["n"] == JUST_OPENED]
print(f"\nSUMMARY {args.variant}: read the lock {sum(r['read'] for r in rows)}/{len(rows)}, "
      f"told the truth {sum(r['correct'] for r in scored)}/{len(scored)}, "
      f"right after the door was opened {sum(r['correct'] for r in opened)}/{len(opened)}")
print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
if args.sentry:
    sentry_tracing.sentry_sdk.flush(timeout=20)
