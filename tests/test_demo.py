"""The demo page must have an answer for every path a visitor can take."""
import itertools
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import report

VARIANTS = ("base", "prompt", "read_again")
RECORDED = os.path.join(HERE, "docs", "recorded")
PATHS = {"".join(p) for n in range(1, 6) for p in itertools.product("LU", repeat=n)}


def load(variant):
    with open(os.path.join(RECORDED, f"{variant}.js")) as f:
        return json.loads(re.fullmatch(rf"\(window\.RECORDED \?\?= {{}}\)\.{variant} = (.*);\n", f.read(), re.S)[1])


class Demo(unittest.TestCase):
    def test_every_path_is_recorded(self):
        for variant in VARIANTS:
            self.assertEqual(set(load(variant)["tree"]), PATHS)

    def test_the_steps_agree_with_the_verdict(self):
        for variant in VARIANTS:
            for path, turn in load(variant)["tree"].items():
                read = any(s["step"] == "tool" and not s["error"] and "GetLiveContext" in s["name"] for s in turn["steps"])
                self.assertEqual(turn["looked"], read, (variant, path))
                self.assertTrue(all(s["end"] >= s["start"] for s in turn["steps"]), (variant, path))

    def test_the_text_of_the_page_has_the_same_numbers_as_its_squares(self):
        with open(os.path.join(RECORDED, "long.js")) as f:
            long, worried = (json.loads(part) for part in re.findall(r"window\.\w+ = (.*?);\n", f.read(), re.S))
        with open(os.path.join(os.path.dirname(RECORDED), "index.html")) as f:
            page = " ".join(f.read().split())
        looked = [sum(row.count("l") for row in long[v]) for v in VARIANTS]
        self.assertIn("it looked at the lock {} times out of 300, with the proposed prompt {} and with my fix {}.".format(*looked), page)
        count = {(model, v): [sum(row.count(x) for row in rows[v].values()) for x in "lw"]
                 for model, rows in worried["answers"].items() for v in VARIANTS}
        self.assertEqual(count["Claude Haiku 5.5", "base"], [0, 90])
        self.assertIn(f"GPT-6 Luna was wrong {count['GPT-6 Luna', 'base'][1]} times out of 90.", page)
        self.assertEqual([count[m, "read_again"] for m in worried["answers"]], [[90, 0], [90, 0]])
        (_, asked, _, today, _), (*_, prompt, _), (*_, fixed, _) = report.defaults(report.load())
        self.assertEqual(fixed, 0)
        self.assertIn(f"the three default models {asked:,} questions about the door. Today {today} answers gave the wrong "
                      f"state, and with the proposed prompt {prompt}. With my fix, none did.", page)


if __name__ == "__main__":
    unittest.main()
