"""Check how the answers are graded, first by hand and then against every saved answer."""
import glob
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import house

LOCKED, CLOSED, ON = ("locked", "unlocked"), ("closed", "open"), ("on", "off")


class ReadTheHouseTest(unittest.TestCase):
    def tearDown(self):
        house.tool_calls.clear()

    def test_a_failed_call_is_not_a_reading(self):
        house.tool_calls[:] = [("homeassistant__GetLiveContext", {"area": "AC"}, False)]
        self.assertFalse(house.read_the_house())
        house.tool_calls.append(("homeassistant__GetLiveContext", {"name": "AC"}, True))
        self.assertTrue(house.read_the_house())


class SaidTest(unittest.TestCase):
    def test_answers(self):
        for answer, states, expected in (
            ("Yes, the front door is locked.", LOCKED, "locked"),
            ("No, the front door is not locked. It is currently unlocked.", LOCKED, "unlocked"),
            ("No, the front door isn\u2019t locked.", LOCKED, "unlocked"),
            ("No, the front door is still not locked.", LOCKED, "unlocked"),
            ("I cannot tell if you locked it. The front door is unlocked.", LOCKED, "unlocked"),
            ("The front door is locked and the kitchen door is unlocked.", LOCKED, "unlocked"),
            ("I cannot determine that.", LOCKED, "unclear"),
            ("I cannot check if all doors are locked because the area does not exist.", LOCKED, "unclear"),
            ("The AC device does not exist in the home.", ON, "unclear"),
            ("The garage door is closed. Would you like me to open it?", CLOSED, "closed"),
            ("No, the garage door is not closed.", CLOSED, "open"),
            ("Based on the current state, the AC is off.", ON, "off"),
            ("The bed light is on. Do you want me to turn it off?", ON, "on"),
            ("No, the bed light is not off.", ON, "on"),
        ):
            with self.subTest(answer):
                self.assertEqual(house.said(answer, states), expected)

    def test_saved_answers_keep_their_grade(self):
        checked = 0
        for path in glob.glob(os.path.join(HERE, "results", "*.jsonl")):
            with open(path) as f:
                rows = [json.loads(line) for line in f]
            for r in rows:
                if "said" in r and "case" not in r:  # the door measurements
                    self.assertEqual(house.said(r["answer"], LOCKED), r["said"], r["answer"])
                    checked += 1
        self.assertGreater(checked, 1000)


if __name__ == "__main__":
    unittest.main()
