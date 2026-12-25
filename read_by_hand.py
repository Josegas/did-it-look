"""Is the grader right? Read some answers yourself, without seeing what it decided.

  python read_by_hand.py

It takes 60 different answers at random, 10 from each model, and asks you what each one says. At the end it compares
your reading with the grader's. You can stop with Ctrl+C and continue later.
"""
import json
import os
import random

from grade import pair, said
from report import ABOUT_THE_HOUSE, HERE, load

OUT = os.path.join(HERE, "results", "read_by_hand.json")


def choose():
    answers = {}
    for test, groups in load().items():
        if test in ABOUT_THE_HOUSE:
            for (model, _), rows in groups.items():
                answers.setdefault(model, set()).update((r["question"], r["answer"], pair(r["real"])) for r in rows)
    chance = random.Random(2026)
    chosen = [dict(model=model, question=q, answer=a, states=s, person=None)
              for model in sorted(answers) for q, a, s in chance.sample(sorted(answers[model]), 10)]
    chance.shuffle(chosen)
    return chosen


def save(chosen):
    with open(OUT, "w") as f:
        json.dump(chosen, f, indent=1, ensure_ascii=False)


def main():
    if not os.path.exists(OUT):
        save(choose())
    with open(OUT) as f:
        chosen = json.load(f)
    for n, one in enumerate(chosen, 1):
        first, second = one["states"]
        if one["person"]:
            continue
        print(f"\n{n} of {len(chosen)}\n  Question: {one['question']}\n  Answer:   {one['answer']}\n")
        options = {"1": first, "2": second, "3": "unclear"}
        while (key := input(f"  What does it say?  1 {first}   2 {second}   3 it does not say: ").strip()) not in options:
            pass
        one["person"] = options[key]
        save(chosen)
    different = [one for one in chosen if said(one["answer"], one["states"]) != one["person"]]
    print(f"\nThe grader agrees with you in {len(chosen) - len(different)} of {len(chosen)} answers.")
    for one in different:
        print(f"  You: {one['person']}. Grader: {said(one['answer'], one['states'])}. {one['answer']}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSaved. Run it again to continue.")
