"""Rebuild the tables of the README from the files in results/.

  python report.py

results/trials/ holds short trial runs and is not counted.
"""
import collections
import glob
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ("base", "prompt", "forget", "expire", "recap")


def load():
    """Return {test: {(model, variant): rows}}."""
    tests = collections.defaultdict(lambda: collections.defaultdict(list))
    for path in sorted(glob.glob(os.path.join(HERE, "results", "*.jsonl"))):
        with open(path) as f:
            for row in map(json.loads, f):
                test = "followup" if "scenario" in row else "wording" if "case" in row else "door"
                tests[test][row["model"], row["variant"]].append(row)
    return tests


def table(head, rows):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def of(rows, test):
    return f"{sum(map(test, rows))}/{len(rows)}"


def ordered(groups):
    return sorted(groups.items(), key=lambda g: (g[0][0], ORDER.index(g[0][1])))


def wrong(row):
    return row["said"] not in ("unclear", row["real"])


def door(groups):
    lines = []
    for (model, variant), rows in ordered(groups):
        counted = [r for r in rows if r["counted"]]
        by_state = {s: [r for r in counted if r["real"] == s] for s in ("unlocked", "locked")}
        looked, memory = ([r["seconds"] for r in rows if r["read"] is x] for x in (True, False))
        lines.append((model, f"`{variant}`", of(rows, lambda r: r["read"]), of(by_state["unlocked"], wrong),
                      of(by_state["locked"], wrong), of([r for r in rows if r["n"] == 5], lambda r: r["correct"]),
                      *(f"{statistics.median(s):.1f} s" if s else "-" for s in (looked, memory))))
    print("## The front door, ten questions per conversation\n")
    table(("Model", "Variant", "Looked at the lock", "Wrong, door open", "Wrong, door locked",
           "Right just after it was opened", "Median time when it looked", "from memory"), lines)


def followup(groups):
    names = list(dict.fromkeys(r["scenario"] for rows in groups.values() for r in rows))
    print("## Follow-up questions that need the previous turn\n")
    table(("Model", "Variant", *names), [
        (model, f"`{variant}`", *(of([r for r in rows if r["scenario"] == n], lambda r: r["ok"]) for n in names))
        for (model, variant), rows in ordered(groups)])


def wording(groups):
    print("## Other devices and other words, second question\n")
    for (model, variant), rows in ordered(groups):
        second = [r for r in rows if r["n"] == 2]
        cases = list(dict.fromkeys(r["case"] for r in second))
        print(f"{model}, `{variant}`\n")
        table(("Case", "Looked", "Right", "Wrong", "No clear answer"), [
            (case, *(of([r for r in second if r["case"] == case], test) for test in (
                lambda r: r["read"], lambda r: r["correct"], wrong, lambda r: r["said"] == "unclear")))
            for case in cases])


if __name__ == "__main__":
    found = load()
    for show in (door, followup, wording):
        if found[show.__name__]:
            show(found[show.__name__])
