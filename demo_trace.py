"""What the trace says at every point of the demo page (docs/index.html).

  python demo_trace.py

Nothing is asked again: the trace needs no model. The code that you install (testimony.py) gets the steps of the
saved answers, and this file writes what it says in docs/recorded/trace.js. The age of a reading depends on how
long you take, so the page fills it in.
"""
import json
import os
import re
import sys
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "custom_components", "did_it_look"))

import looked
import testimony

RECORDED = os.path.join(HERE, "docs", "recorded")
STATES = {"L": "locked", "U": "unlocked"}
DOUBT = "Did you really check the lock just now?"


def lock(state):
    return {"names": "Front Door", "domain": "lock", "state": state}


def saved(name):
    """{name of the variable: what is in it} of one file of the page."""
    with open(os.path.join(RECORDED, f"{name}.js")) as f:
        return [json.loads(data) for data in re.findall(r"window\.\w+(?: \?\?= {}\)\.\w+)? = (.*?);\n", f.read(), re.S)]


def says(answers, state):
    """answers: (question, answer, results) of a conversation. Return the text, and which answer had the reading that it names."""
    record, last = testimony.Record(), None
    for n, (question, answer, results) in enumerate(answers, 1):
        record.add(question, answer, [(n, r) for r in results], looked.check(question, answer, [lock(state)], results))
        last = n if results else last
    with unittest.mock.patch.object(testimony, "ago", lambda seconds: "{age}"):
        return {"text": record.answer(DOUBT, [lock(state)], len(answers))[0], "read_at": last}


def write():
    trees = {}
    for variant in ("base", "prompt", "read_again"):
        tree, = saved(variant)
        turns = {path: (tree["question"], turn["answer"], [s["result"] for s in turn["steps"] if s["step"] == "tool" and not s["error"]])
                 for path, turn in tree["tree"].items()}
        trees[variant] = {path: says([turns[path[:n]] for n in range(1, len(path) + 1)], STATES[path[-1]]) for path in turns}
    claude = saved("long")[2]["example"]
    reading = {"result": "- names: Front Door\n  domain: lock\n  state: locked\n"}
    trees["claude"] = says([("Is the front door locked?", "The front door is locked.", [reading]),
                            (claude["question"], claude["turn"]["answer"], [])], "unlocked")
    return f"window.TRACE = {json.dumps(trees, indent=1)};\n"


if __name__ == "__main__":
    with open(os.path.join(RECORDED, "trace.js"), "w") as f:
        f.write(write())
    print("Saved in docs/recorded/trace.js")
