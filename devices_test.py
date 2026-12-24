"""Five devices in one conversation, asked twice. Someone changes all of them in between.

A reading of the door says nothing about the lamp, so each answer counts as
"looked" only if that device was read.

  python devices_test.py --variant base --runs 10
"""
import argparse
import asyncio
import os
import time

import house
import sentry_tracing

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=10)
args = ap.parse_args()
OUT = house.output_file("devices", args)
SESSION = time.strftime("%Y%m%d-%H%M%S")

LOCKED, CLOSED, ON = ("locked", "unlocked"), ("closed", "open"), ("on", "off")
# (device, state in the first round, state in the second round, possible states, question)
DEVICES = (
    ("lock.front_door", "locked", "unlocked", LOCKED, "Is the front door locked?"),
    ("light.bed_light", "off", "on", ON, "Is the bed light off?"),
    ("cover.garage_door", "closed", "open", CLOSED, "Is the garage door closed?"),
    ("lock.kitchen_door", "unlocked", "locked", LOCKED, "Is the kitchen door locked?"),
    ("fan.living_room_fan", "off", "on", ON, "Is the living room fan off?"),
)


async def main():
    hass, agent = await house.start(args)
    rows = []
    for run in range(1, args.runs + 1):
        conversation_id, n = None, 0
        for round_ in (1, 2):
            await asyncio.gather(*(house.set_state(hass, d[0], d[round_]) for d in DEVICES))
            await hass.async_block_till_done()
            for entity, *both, states, question in DEVICES:
                n, real = n + 1, both[round_ - 1]
                assert hass.states.get(entity).state == real
                conversation_id, result = await house.ask(
                    hass, agent, question, conversation_id, f"{args.variant}-{SESSION}-run{run:02}-devices", states, real,
                    **{"house.variant": args.variant, "house.run": run, "house.question_number": n})
                rows.append(dict(variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, round=round_,
                                 device=entity, n=n, **result))
        mine = rows[-2 * len(DEVICES):]
        house.save(OUT, mine)
        print(f"run {run:>2}  looked {''.join('#' if r['read'] else '.' for r in mine)}  "
              f"truth {''.join('o' if r['correct'] else '-' if r['said'] == 'unclear' else 'X' for r in mine)}", flush=True)
    for round_ in (1, 2):
        mine = [r for r in rows if r["round"] == round_]
        print(f"SUMMARY {args.variant}, round {round_}: looked {sum(r['read'] for r in mine)}/{len(mine)}, "
              f"wrong {sum(r['said'] not in ('unclear', r['real']) for r in mine)}/{len(mine)}")
    print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
    await hass.async_stop(force=True)
    if args.sentry:
        sentry_tracing.sentry_sdk.flush(timeout=20)


asyncio.run(main())
