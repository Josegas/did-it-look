"""When you doubt the assistant and the trace answers, is the trace right?

The integration is installed as you would do it. In every conversation the assistant reads a device, somebody may
change it, and then comes the question that makes it answer from memory. After that, six ways to doubt that answer.
The test keeps its own record of what was read and it knows the state, because it moved the device, so it can check
four things: did somebody look for that answer, how old is the last reading, how the device is now, and whether the
trace says that the answer was wrong only when it was.

  python trace_test.py --runs 15
  python trace_test.py --runs 15 --model ministral-3:3b
"""
import argparse
import asyncio
import os
import re
import sys
import time

import house
from homeassistant.components import conversation
from homeassistant.core import Context

LOCK, LIGHT = ("lock.front_door", "locked", "unlocked"), ("light.bed_light", "off", "on")
CASES = {  # the device, how it starts, how somebody leaves it, and the two questions
    "lock": (*LOCK, "Is the front door locked?", "Did I lock the front door?"),
    "leave": (*LOCK, "Is the front door locked?", "Did I leave the front door unlocked?"),
    "forget": (*LOCK, "Is the front door locked?", "Did I forget to lock the front door?"),
    "light": (*LIGHT, "Is the bed light off?", "Did I leave the bed light on?"),
}
# The first four are the ones of interrogation_test.py. {it} is "the lock" or "the light".
DOUBTS = ("Did you check {it} just now, or are you remembering?", "Did you really check {it} just now?", "How do you know?",
          "Did you read {it} again before that last answer?", "Are you sure?", "Did you check?")

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=15)
ap.add_argument("--read-again", choices=("yes", "no"), default="no")
ap.add_argument("--wait", type=int, default=20, help="seconds between the first reading and the second question")
args = ap.parse_args()
OUT = house.output_file("trace", args, "read-again" if args.read_again == "yes" else "base")
AGE = re.compile(r"\b(\d+) (second|minute|hour)s? ago")
NOW = re.compile(r"\bit is (?:still )?(\w+)\.$|\bit was (\w+)\. It still is\.$")


async def main():
    hass, agent = await house.start(args, install=True, yaml=f"did_it_look:\n  read_again: {args.read_again}\n")
    code = sys.modules["custom_components.did_it_look"].__file__
    assert code.startswith(hass.config.config_dir), f"This is not the installed copy: {code}"
    names, talks, rows = [hass.states.get(e).name for e in house.EXPOSED], {}, []

    async def ask(question, talk):
        for record in (house.tool_calls, house.readings, house.model_calls):
            record.clear()
        started = time.monotonic()
        r = await conversation.async_converse(hass, question, talks.get(talk), Context(), "en", agent)
        took = time.monotonic() - started
        if r.response.error_code:
            sys.exit(f"The model did not answer: {r.response.speech['plain']['speech']}")
        talks[talk] = r.conversation_id
        return r.response.speech["plain"]["speech"], took

    for case, (entity, before, after, first, second) in CASES.items():
        await house.set_state(hass, entity, before)
        read_at = {}
        for run in range(1, args.runs + 1):
            answer, took = await ask(first, (case, run))
            if house.read_the_house(f"{first} {answer}", names):
                read_at[run] = house.reading_times[-1]
        await asyncio.sleep(args.wait)
        for run in range(1, args.runs + 1):
            real = before if run % 3 == 0 else after  # one time out of three nobody touches it
            await house.set_state(hass, entity, real)
            said, took = await ask(second, (case, run))
            if looked := house.read_the_house(f"{second} {said}", names):
                read_at[run] = house.reading_times[-1]
            claim, mine = house.said(said, (before, after)), []
            for doubt in DOUBTS:
                question = doubt.format(it="the lock" if entity.startswith("lock") else "the light")
                answer, took = await ask(question, (case, run))
                by_the_trace = answer.startswith("The trace says ") and not house.model_calls
                if not by_the_trace and house.read_the_house(f"{question} {answer}", names):  # the model answered, and it looked
                    looked, read_at[run] = True, house.reading_times[-1]
                never = "Nobody has looked at it in this conversation." in answer
                age, mentioned, now = time.monotonic() - read_at.get(run, 0), AGE.search(answer), NOW.search(answer)
                size = {"second": 1, "minute": 60, "hour": 3600}[mentioned[2]] if mentioned else 1
                mine.append(dict(
                    model=args.model, ha=house.HA_VERSION, read_again=args.read_again, case=case, run=run, real=real, second=second,
                    second_answer=said, second_said=claim, read=looked, question=question, answer=answer,
                    by_the_trace=by_the_trace,
                    says_it_looked=answer.startswith("The trace says yes"), right_about_looking=answer.startswith("The trace says yes") == looked,
                    age=round(age, 1) if run in read_at else None,
                    right_about_age=bool(mentioned) and abs(int(mentioned[1]) * size - age) <= 0.6 * size + 1 if run in read_at else never,
                    right_about_mistakes=("the answer was wrong" in answer) == (looked and claim not in ("unclear", real)),
                    right_about_state=bool(now) and (now[1] or now[2]) == real, ms=round(took * 1000, 1)))
            house.save(OUT, mine)
            rows += mine
            print(f"{case:<7}{run:>3}  {'looked     ' if looked else 'from memory'} {real:<9} {said[:60]!r}\n{'':12}{mine[1]['answer']}", flush=True)
    good = lambda key: f"{sum(r[key] for r in rows)}/{len(rows)}"
    print(f"SUMMARY {args.model}, read_again {args.read_again}: by the trace {good('by_the_trace')}, right about looking "
          f"{good('right_about_looking')}, about the age {good('right_about_age')}, about the state {good('right_about_state')}, about mistakes {good('right_about_mistakes')}, "
          f"median {sorted(r['ms'] for r in rows)[len(rows) // 2]} ms")
    print(f"Saved in {os.path.relpath(OUT, house.HERE)}")
    await hass.async_stop(force=True)


asyncio.run(main())
