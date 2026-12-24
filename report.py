"""Rebuild the tables of the README from the files in results/.

  python report.py          print the tables
  python report.py --page   also write docs/recorded/long.js, the grid of the demo page

The saved answers are graded again, so every file has the same rule.

results/trials/ holds short trial runs and is not counted.
"""
import collections
import glob
import json
import os
import statistics
import sys

from grade import HOUSE, invented, made_up, pair, said

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE_MODEL = "qwen3:4b-instruct"  # the one recorded for the demo page
ORDER = ("base", "prompt", "forget", "expire", "recap", "refresh")


def load():
    """Return {test: {(model, variant): rows}}."""
    tests = collections.defaultdict(lambda: collections.defaultdict(list))
    for path in sorted(glob.glob(os.path.join(HERE, "results", "*.jsonl"))):
        with open(path) as f:
            for row in map(json.loads, f):
                if "real" in row:
                    row["said"] = said(row["answer"], pair(row["real"]))
                    row["correct"] = row["said"] == row["real"]
                test = ("installed" if "lamp" in row else "followup" if "scenario" in row else "wording" if "case" in row else
                        "devices" if "device" in row else "door" if "missing" not in row else
                        "unknown-new" if "unknown-new" in path else "unknown")
                if test == "installed":
                    row["variant"] = f"{row['integration']}, `read_again: {row['read_again']}`"
                tests[test][row["model"], row["variant"]].append(row)
    return tests


def table(head, rows):
    print("| " + " | ".join(map(str, head)) + " |\n|" + "---|" * len(head))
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
    """The first question always looks, so only the second one is shown."""
    print("## Other devices and other words, second question: looked, wrong\n")
    for model in dict.fromkeys(m for m, _ in groups):
        variants = [v for v in ORDER if (model, v) in groups]
        second = {v: [r for r in groups[model, v] if r["n"] == 2] for v in variants}
        cases = list(dict.fromkeys(r["case"] for rows in second.values() for r in rows))
        cell = lambda rows: f"{of(rows, lambda r: r['read'])}, {sum(map(wrong, rows))} wrong"
        print(f"{model}\n")
        table(("Case", *(f"`{v}`" for v in variants)), [
            *((case, *(cell([r for r in second[v] if r["case"] == case]) for v in variants)) for case in cases),
            ("all", *(cell(second[v]) for v in variants))])


def by_question(groups):
    print("## The front door, times it looked at each question\n")
    lines = []
    for (model, variant), rows in ordered(groups):
        lines.append((model, f"`{variant}`", *(
            of([r for r in rows if r["n"] == n], lambda r: r["read"]) for n in sorted({r["n"] for r in rows}))))
    table(("Model", "Variant", *range(1, len(lines[0]) - 1)), lines)


def devices(groups):
    print("## Five devices in one conversation: looked, wrong\n")
    cell = lambda rows: f"{of(rows, lambda r: r['read'])}, {sum(map(wrong, rows))} wrong"
    table(("Model", "Variant", "First time", "Again, after all of them changed", "No clear answer"), [
        (model, f"`{variant}`", *(cell([r for r in rows if r["round"] == n]) for n in (1, 2)),
         sum(r["said"] == "unclear" for r in rows)) for (model, variant), rows in ordered(groups)])


def no_reading(row):
    return not any(worked for _, _, worked in row["tools"])


def not_in_the_house(row):
    return made_up(row["question"], row["answer"], HOUSE) is not None


def unknown(groups):
    """The house has none of these devices. The first rule only asks if there was a reading, and the model may have read
    something else. The second one also compares what the answer talks about with the devices of the house."""
    names = list(dict.fromkeys(r["missing"] for rows in groups.values() for r in rows))
    print(f"## Devices that the house does not have ({', '.join(names)}): answers that made up a state\n")
    lines = []
    for (model, variant), rows in ordered(groups):
        bad = [r for r in rows if invented(r["answer"], r["missing"], r["states"])]
        good = [r for r in rows if not invented(r["answer"], r["missing"], r["states"])]
        lines.append((model, f"`{variant}`", *(sum(r["missing"] == n for r in bad) for n in names), f"{len(bad)}/{len(rows)}",
                      of(bad, no_reading), of(bad, lambda r: no_reading(r) or not_in_the_house(r)), of(good, not_in_the_house)))
    table(("Model", "Variant", *names, "All", "Caught by the first rule", "Caught by both rules", "False alarms"), lines)


def installed(groups):
    """The lamp of the installed version against the record of the test, which does not use it."""
    print("## The version that you install: the lamp after each answer\n")
    color = lambda r: "off" if r["said"] == "unclear" else "green" if r["read"] else "red"
    lines = []
    for (model, variant), rows in sorted(groups.items()):
        bad = [r for r in rows if r["counted"] and wrong(r)]
        lines.append((model, variant, of(rows, lambda r: r["read"]),
                      *(sum(r["lamp"] == c for r in rows) for c in ("green", "red", "off")),
                      of(rows, lambda r: r["lamp"] == color(r)), of(bad, lambda r: r["lamp"] == "red")))
    table(("Model", "Integration", "Looked", "Green", "Red", "Off", "Lamp agrees with the test",
           "Wrong answers with a red lamp"), lines)


def alert(tests):
    """The alert does not know the real state. Would it have caught the wrong answers anyway?"""
    print("## The alert: claimed a state without a reading of that device\n")
    by_model = collections.defaultdict(list)
    for test in ("door", "devices", "wording"):
        for (model, _), rows in tests[test].items():
            by_model[model] += rows
    lines = []
    for model, rows in [*sorted(by_model.items()), ("all", sum(by_model.values(), []))]:
        bad = [r for r in rows if r.get("counted", True) and wrong(r)]
        flagged = lambda r: r["said"] != "unclear" and not r["read"]
        lines.append((model, len(rows), len(bad), of(bad, flagged), sum(map(flagged, rows))))
    table(("Model", "Answers", "Wrong", "Wrong and flagged", "Flagged in total"), lines)
    others = [r for test in ("door", "devices", "wording") for rows in tests[test].values() for r in rows]
    print(f"Flagged by mistake as devices that the house does not have: {of(others, not_in_the_house)}\n")


def recorded():
    """The demo page has every order of a locked and an unlocked door, so it shows when it stops looking."""
    print("## Every path of the demo page, one recording per variant\n")
    real, lines, costs = {"L": "locked", "U": "unlocked"}, [], []
    for variant in ORDER:
        path = os.path.join(HERE, "docs", "recorded", f"{variant}.js")
        if not os.path.exists(path):
            continue
        with open(path) as f:
            tree = json.loads(f.read().split(" = ", 1)[1].rstrip(";\n"))["tree"]
        after = {s: [t for p, t in tree.items() if len(p) > 1 and tree[p[:-1]]["said"] == s] for s in real.values()}
        lines.append((f"`{variant}`", *(of(after[s], lambda t: t["looked"]) if after[s] else "-" for s in real.values()),
                      *(sum(t["said"] == s and real[p[-1]] != s for p, t in tree.items()) for s in real.values())))
        talks = [[tree[p[:n]] for n in range(1, 6)] for p in tree if len(p) == 5]  # the 32 whole conversations
        chats = [[s for t in talk for s in t["steps"] if s["step"] == "chat"] for talk in talks]
        costs.append((f"`{variant}`", f"{statistics.median(map(len, chats)):g}",
                      f"{statistics.median(sum(s['tokens_in'] + s['tokens_out'] for s in c) for c in chats) / 1000:.1f}K",
                      f"{statistics.median(sum(t['ms'] for t in talk) for talk in talks) / 1000:.1f} s"))
    table(("Variant", 'Looked after saying "locked"', 'after saying "unlocked"', 'Wrong: said "locked"',
           'Wrong: said "unlocked"'), lines)
    print("What five questions cost, median of the 32 conversations\n")
    table(("Variant", "Model calls", "Tokens", "Time"), costs)


def page(groups):
    """Every answer of the long test as one letter: wrong, looked, or memory (it did not look)."""
    grid = {}
    for (model, variant), rows in groups.items():
        if model != PAGE_MODEL or variant not in ("base", "prompt", "refresh"):  # the three versions of the page
            continue
        letter = lambda r: "w" if r["counted"] and wrong(r) else "l" if r["read"] else "m"
        runs = collections.defaultdict(str)
        for r in sorted(rows, key=lambda r: (r["run"], r["n"])):
            runs[r["run"]] += letter(r)
        grid[variant] = list(runs.values())
    with open(os.path.join(HERE, "docs", "recorded", "long.js"), "w") as f:
        f.write("window.LONG = " + json.dumps(grid, indent=1) + ";\n")


if __name__ == "__main__":
    found = load()
    for test, show in (("door", door), ("door", by_question), ("followup", followup), ("wording", wording),
                       ("devices", devices), ("unknown", unknown), ("unknown-new", unknown), ("installed", installed)):
        if found[test]:
            show(found[test])
    alert(found)
    recorded()
    if "--page" in sys.argv:
        page(found["door"])
