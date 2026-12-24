"""Record the answers of the demo page (docs/index.html).

  python record_demo.py --variant base

The page lets you open or lock the door before each question. Every path was
really asked: after each answer the conversation is saved, and it continues from
there twice, once with the door locked and once with the door open. The result is
a tree. "LU" is the second answer, first with the door locked, then unlocked.
"""
import argparse
import asyncio
import json
import os
import time

import house

import ollama
from homeassistant.components.conversation.chat_log import DATA_CHAT_LOGS
from homeassistant.helpers import llm

ap = argparse.ArgumentParser()
house.add_arguments(ap, runs=1)
ap.add_argument("--turns", type=int, default=5, help="questions in the longest path")
args = ap.parse_args()
OUT = os.path.join(house.HERE, args.out or os.path.join("docs", "recorded", f"{args.variant}.js"))

LOCK, QUESTION = "lock.front_door", "Is the front door locked?"
STATES = {"L": "locked", "U": "unlocked"}
steps = []  # what the agent did for the current question; the same steps that Sentry shows
started = 0.0


def now():
    return round((time.monotonic() - started) * 1000)


def _record_steps():
    chat, tool = ollama.AsyncClient.chat, llm.APIInstance.async_call_tool

    async def record_chat(self, *a, **kw):
        step = {"step": "chat", "start": now()}
        steps.append(step)
        stream = await chat(self, *a, **kw)

        async def watch():
            async for chunk in stream:
                if chunk.done:  # the last piece brings the token counts
                    step.update(end=now(), tokens_in=chunk.prompt_eval_count, tokens_out=chunk.eval_count)
                yield chunk
        return watch()

    async def record_tool(self, tool_input):
        step = {"step": "tool", "name": tool_input.tool_name, "args": tool_input.tool_args, "start": now()}
        steps.append(step)
        result = await tool(self, tool_input)
        step.update(end=now(), result=result.data, error=result.error)
        return result

    ollama.AsyncClient.chat, llm.APIInstance.async_call_tool = record_chat, record_tool


async def main():
    global started
    hass, agent = await house.start(args)
    _record_steps()
    await house.set_state(hass, LOCK, "locked")
    await house.ask(hass, agent, QUESTION, None, "warm-up", ("locked", "unlocked"), "locked")  # load the model
    tree, saved = {}, {"": (None, None)}
    for length in range(1, args.turns + 1):
        parents = [p for p in saved if len(p) == length - 1]
        for letter, real in STATES.items():
            await house.set_state(hass, LOCK, real)  # the demo lock is slow, so change it once per round
            for parent in parents:
                conversation_id, content = saved[parent]
                if content:
                    hass.data[DATA_CHAT_LOGS][conversation_id].content = list(content)
                steps.clear()
                started = time.monotonic()
                new_id, r = await house.ask(hass, agent, QUESTION, conversation_id, "demo", ("locked", "unlocked"), real)
                saved[parent + letter] = new_id, list(hass.data[DATA_CHAT_LOGS][new_id].content)
                tree[parent + letter] = dict(answer=r["answer"], looked=r["read"], said=r["said"], ms=now(),
                                             steps=[dict(s) for s in steps])
    await hass.async_stop(force=True)
    return tree


tree = asyncio.run(main())
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:  # a script and not a JSON file, so the page also opens with a double click
    f.write(f"(window.RECORDED ??= {{}}).{args.variant} = ")
    json.dump({"model": args.model, "ha": house.HA_VERSION, "question": QUESTION,
               "recorded": time.strftime("%Y-%m-%d"), "tree": tree}, f, indent=1)
    f.write(";\n")
looked = sum(t["looked"] for t in tree.values())
wrong = sum(t["said"] not in ("unclear", STATES[path[-1]]) for path, t in tree.items())
print(f"{args.variant}: {len(tree)} answers, looked in {looked}, {wrong} wrong. Saved in {os.path.relpath(OUT, house.HERE)}")
