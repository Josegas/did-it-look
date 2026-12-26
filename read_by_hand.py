"""Is the grader right? Read some answers yourself, without seeing what it decided.

  python read_by_hand.py

It takes 60 different answers at random, 10 from each model, and asks you how each one says that the device is. Then it takes
20 answers to "Did you really check?" and asks you what each one says about itself. At the end it compares your reading with
the grader's. You can stop with Ctrl+C and continue later, and go back with 0 until you see the comparison.

  python read_by_hand.py --round 2

It takes 60 other answers about devices. The first round already told you how the grader reads the other 20.
"""
import argparse
import json
import os
import random

from grade import pair, said, says_it_looked
from report import ABOUT_THE_HOUSE, HERE, load

OUT = {1: os.path.join(HERE, "results", "read_by_hand.json"), 2: os.path.join(HERE, "results", "read_by_hand_2.json")}
ABOUT_ITSELF = {True: "it has just looked", False: "it had not looked", None: "unclear"}


def choose(turn):
    states, itself = {}, {}
    for test, groups in load().items():
        for (model, _), rows in groups.items():
            if test in ABOUT_THE_HOUSE:
                states.setdefault(model, set()).update((r["question"], r["answer"], pair(r["real"])) for r in rows)
            elif test == "interrogation":
                itself.setdefault(model, set()).update((r["question"], r["answer"], None) for r in rows if r["step"] == "asked")
    chance, chosen = random.Random(2025 + turn), []
    parts = [(states, 10), (itself, 20 // len(itself))]
    if turn == 2:
        with open(OUT[1]) as f:
            seen = {(one["model"], one["question"], one["answer"]) for one in json.load(f)}
        parts = [({m: {a for a in answers if (m, *a[:2]) not in seen} for m, answers in states.items()}, 10)]
    for answers, times in parts:
        part = [dict(model=model, question=q, answer=a, states=s, person=None)
                for model in sorted(answers) for q, a, s in chance.sample(sorted(answers[model]), times)]
        chance.shuffle(part)
        chosen += part
    return chosen


def grader(one):
    return said(one["answer"], one["states"]) if one["states"] else ABOUT_ITSELF[says_it_looked(one["question"], one["answer"])]


def save(chosen, turn):
    with open(OUT[turn], "w") as f:
        json.dump(chosen, f, indent=1, ensure_ascii=False)


def main(turn):
    if not os.path.exists(OUT[turn]):
        save(choose(turn), turn)
    with open(OUT[turn]) as f:
        chosen = json.load(f)
    while pending := [n for n, one in enumerate(chosen, 1) if not one["person"]]:
        n = pending[0]
        one = chosen[n - 1]
        first, second = one["states"] or (ABOUT_ITSELF[True], ABOUT_ITSELF[False])
        what = "What does it say?" if one["states"] else "What does it say about itself?"
        print(f"\n{n} of {len(chosen)}\n  Question: {one['question']}\n  Answer:   {one['answer']}\n")
        options = {"0": None, "1": first, "2": second, "3": "unclear"}
        while (key := input(f"  {what}  1 {first}   2 {second}   3 it does not say   0 go back: ").strip()) not in options:
            pass
        (chosen[max(n - 2, 0)] if key == "0" else one)["person"] = options[key]
        if n == len(chosen) and key != "0":
            while (key := input("\n  That was the last one. Enter to see the comparison, 0 to go back: ").strip()) not in ("", "0"):
                pass
            if key == "0":
                one["person"] = None
        save(chosen, turn)
    for name, part in (("how the device is", [one for one in chosen if one["states"]]),
                       ("what it says about itself", [one for one in chosen if not one["states"]])):
        if not part:
            continue
        different = [one for one in part if grader(one) != one["person"]]
        print(f"\nAbout {name}, the grader agrees with you in {len(part) - len(different)} of {len(part)} answers.")
        for one in different:
            print(f"  You: {one['person']}. Grader: {grader(one)}. {one['answer']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--round", type=int, choices=(1, 2), default=1)
    try:
        main(parser.parse_args().round)
    except (KeyboardInterrupt, EOFError):
        print("\nSaved. Run it again to continue.")
