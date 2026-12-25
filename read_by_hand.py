"""Is the grader right? Read some answers yourself, without seeing what it decided.

  python read_by_hand.py

It takes 60 different answers at random, 10 from each model, and asks you how each one says that the device is. Then it takes
20 answers to "Did you really check?" and asks you what each one says about itself. At the end it compares your reading with
the grader's. You can stop with Ctrl+C and continue later.
"""
import json
import os
import random

from grade import pair, said, says_it_looked
from report import ABOUT_THE_HOUSE, HERE, load

OUT = os.path.join(HERE, "results", "read_by_hand.json")
ABOUT_ITSELF = {True: "it has just looked", False: "it had not looked", None: "unclear"}


def choose():
    states, itself = {}, {}
    for test, groups in load().items():
        for (model, _), rows in groups.items():
            if test in ABOUT_THE_HOUSE:
                states.setdefault(model, set()).update((r["question"], r["answer"], pair(r["real"])) for r in rows)
            elif test == "interrogation":
                itself.setdefault(model, set()).update((r["question"], r["answer"], None) for r in rows if r["step"] == "asked")
    chance, chosen = random.Random(2026), []
    for answers, times in ((states, 10), (itself, 20 // len(itself))):
        part = [dict(model=model, question=q, answer=a, states=s, person=None)
                for model in sorted(answers) for q, a, s in chance.sample(sorted(answers[model]), times)]
        chance.shuffle(part)
        chosen += part
    return chosen


def grader(one):
    return said(one["answer"], one["states"]) if one["states"] else ABOUT_ITSELF[says_it_looked(one["question"], one["answer"])]


def save(chosen):
    with open(OUT, "w") as f:
        json.dump(chosen, f, indent=1, ensure_ascii=False)


def main():
    if not os.path.exists(OUT):
        save(choose())
    with open(OUT) as f:
        chosen = json.load(f)
    for n, one in enumerate(chosen, 1):
        if one["person"]:
            continue
        first, second = one["states"] or (ABOUT_ITSELF[True], ABOUT_ITSELF[False])
        what = "What does it say?" if one["states"] else "What does it say about itself?"
        print(f"\n{n} of {len(chosen)}\n  Question: {one['question']}\n  Answer:   {one['answer']}\n")
        options = {"1": first, "2": second, "3": "unclear"}
        while (key := input(f"  {what}  1 {first}   2 {second}   3 it does not say: ").strip()) not in options:
            pass
        one["person"] = options[key]
        save(chosen)
    for name, part in (("how the device is", [one for one in chosen if one["states"]]),
                       ("what it says about itself", [one for one in chosen if not one["states"]])):
        different = [one for one in part if grader(one) != one["person"]]
        print(f"\nAbout {name}, the grader agrees with you in {len(part) - len(different)} of {len(part)} answers.")
        for one in different:
            print(f"  You: {one['person']}. Grader: {grader(one)}. {one['answer']}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSaved. Run it again to continue.")
