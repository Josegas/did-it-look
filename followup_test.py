"""What does each fix cost? Ask things that only make sense with the previous turn.

  python followup_test.py --variant base --runs 10
"""
import argparse
import asyncio
import os
import time

import house

from homeassistant.components import conversation
from homeassistant.core import Context

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=10)
args = ap.parse_args()
OUT = house.output_file("followup", args)

FRONT, KITCHEN = "lock.front_door", "lock.kitchen_door"
BED, CEILING, KITCHEN_LIGHTS = "light.bed_light", "light.ceiling_lights", "light.kitchen_lights"
WATCHED = (FRONT, KITCHEN, BED, CEILING, KITCHEN_LIGHTS)

# name: (states before, questions, states expected after, check of the last answer)
SCENARIOS = {
    "other door": ({FRONT: "locked", KITCHEN: "unlocked"},
                   ["Is the front door locked?", "And the kitchen door?"], {}, lambda a: "unlocked" in a or "not locked" in a),
    "turn it off": ({BED: "on", CEILING: "on", KITCHEN_LIGHTS: "on"},
                    ["Is the bed light on?", "Turn it off."], {BED: "off"}, None),
    "lock it": ({FRONT: "unlocked", KITCHEN: "unlocked"},
                ["Is the kitchen door locked?", "Lock it."], {KITCHEN: "locked"}, None),
    "what did I ask": ({FRONT: "locked"},
                       ["Is the front door locked?", "What did I just ask you about?"], {},
                       # "The front door is locked" repeats the state, it does not answer this
                       lambda a: "front door" in a and ("ask" in a or "question" in a)),
}


async def main():
    hass, agent = await house.start(args)
    rows = []
    for run in range(1, args.runs + 1):
        for name, (before, questions, changes, check) in SCENARIOS.items():
            for entity, state in before.items():
                await house.set_state(hass, entity, state)
            start = {e: hass.states.get(e).state for e in WATCHED}
            assert before.items() <= start.items()
            conversation_id, turns, t0 = None, [], time.monotonic()
            for question in questions:
                house.tool_calls.clear()
                r = await conversation.async_converse(hass, question, conversation_id, Context(), "en", agent)
                conversation_id = r.conversation_id
                turns.append(dict(question=question, answer=r.response.speech.get("plain", {}).get("speech", ""),
                                  tools=list(house.tool_calls), error=bool(r.response.error_code)))
            await hass.async_block_till_done()
            after = {e: hass.states.get(e).state for e in WATCHED}
            last = turns[-1]["answer"].lower().replace("\u2019", "'")
            house_ok = after == {**start, **changes}
            rows.append(dict(variant=args.variant, model=args.model, ha=house.HA_VERSION, run=run, scenario=name,
                             ok=house_ok and (check is None or check(last)),
                             changed={e: after[e] for e in WATCHED if after[e] != start[e]},
                             seconds=round(time.monotonic() - t0, 1), turns=turns))
        mine = rows[-len(SCENARIOS):]
        house.save(OUT, mine)
        print(f"run {run:>2}  " + "  ".join(f"{r['scenario']}: {'ok' if r['ok'] else 'NO'}" for r in mine), flush=True)
    await hass.async_stop(force=True)
    return rows


rows = asyncio.run(main())
print(f"\nSUMMARY {args.variant}: " + ", ".join(
    f"{name} {sum(r['ok'] for r in rows if r['scenario'] == name)}/{args.runs}" for name in SCENARIOS))
print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
