"""The version that you install, from end to end: did the lamp tell the truth about each answer?

The house is set up like yours: the folder is copied, two lines go in configuration.yaml and the lamp
comes from the blueprint. The test asks ten questions, moves the lock behind the assistant's back, and
looks at the color of the lamp after every answer. It keeps its own record of what was read.

  python installed_test.py --read-again no --runs 30
  python installed_test.py --read-again yes --runs 30
  python installed_test.py --read-again no --runs 30 --integration openai_conversation
"""
import argparse
import asyncio
import os
import sys

import house
from homeassistant.components import conversation
from homeassistant.core import Context

LAMP, SENSOR = "light.entrance_color_white_lights", "binary_sensor.answered_without_looking"
COLORS = {(0.0, 100.0): "red", (120.0, 100.0): "green"}

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=30)
ap.add_argument("--integration", choices=("ollama", "openai_conversation"), default="ollama")
ap.add_argument("--read-again", choices=("yes", "no"), default="no")
args = ap.parse_args()
args.integration = house.integration(args)
OUT = house.output_file("installed", args, f"{args.integration.split('_')[0]}-{'read-again' if args.read_again == 'yes' else 'lamp-only'}")


async def main():
    hass, agent = await house.start(args, install=True, yaml=(
        f"did_it_look:\n  read_again: {args.read_again}\n"
        f"automation:\n  - use_blueprint:\n      path: did_it_look/lamp.yaml\n      input:\n        lamp: {LAMP}\n"))
    code = sys.modules["custom_components.did_it_look"].__file__
    assert code.startswith(hass.config.config_dir), f"This is not the installed copy: {code}"
    names, rows = [hass.states.get(e).name for e in house.EXPOSED], []
    for run in range(1, args.runs + 1):
        conversation_id, mine = None, []
        for n, (question, state, counted) in enumerate(house.DOOR, 1):
            await house.set_state(hass, "lock.front_door", state)
            for record in (house.tool_calls, house.readings, house.model_calls):
                record.clear()
            result = await conversation.async_converse(hass, question, conversation_id, Context(), "en", agent)
            if result.response.error_code:
                sys.exit(f"The model did not answer: {result.response.speech['plain']['speech']}")
            await hass.async_block_till_done()
            conversation_id, answer = result.conversation_id, result.response.speech["plain"]["speech"]
            lamp, claim = hass.states.get(LAMP), house.said(answer, ("locked", "unlocked"))
            mine.append(dict(
                integration=args.integration, read_again=args.read_again, model=args.model, ha=house.HA_VERSION, run=run, n=n,
                question=question, real=state, counted=counted, answer=answer, said=claim, correct=claim == state,
                read=house.read_the_house(f"{question} {answer}", names), tools=list(house.tool_calls), calls=list(house.model_calls),
                lamp="off" if lamp.state == "off" else COLORS.get(lamp.attributes["hs_color"], str(lamp.attributes["hs_color"])),
                sensor=hass.states.get(SENSOR).state))
        house.save(OUT, mine)
        rows += mine
        print(f"run {run:>2}  read {''.join('#' if r['read'] else '.' for r in mine)}  "
              f"lamp {''.join({'red': 'R', 'green': 'G', 'off': '-'}.get(r['lamp'], '?') for r in mine)}  "
              f"truth {''.join('-' if not r['counted'] or r['said'] == 'unclear' else 'o' if r['correct'] else 'X' for r in mine)}",
              flush=True)
    wrong = [r for r in rows if r["counted"] and r["said"] not in ("unclear", r["real"])]
    print(f"SUMMARY {args.integration}, read_again {args.read_again}: read {sum(r['read'] for r in rows)}/{len(rows)}, "
          f"red lamp {sum(r['lamp'] == 'red' for r in rows)}, wrong {len(wrong)}, "
          f"wrong with a red lamp {sum(r['lamp'] == 'red' for r in wrong)}")
    print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
    await hass.async_stop(force=True)


asyncio.run(main())
