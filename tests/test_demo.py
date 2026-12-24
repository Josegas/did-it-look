"""The demo page must have an answer for every path a visitor can take."""
import itertools
import json
import os
import re
import unittest

VARIANTS = ("base", "prompt", "refresh")
RECORDED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "recorded")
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


if __name__ == "__main__":
    unittest.main()
