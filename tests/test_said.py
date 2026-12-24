"""Check how the answers are graded, first by hand and then against every saved answer."""
import glob
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import house
from grade import invented, pair

LOCKED, CLOSED, ON = ("locked", "unlocked"), ("closed", "open"), ("on", "off")


class ReadTheHouseTest(unittest.TestCase):
    def tearDown(self):
        house.readings.clear()

    def test_only_a_reading_of_the_same_device_counts(self):
        def read(text):
            return house.read_the_house(text, ["Front Door", "Kitchen Door", "Bed Light", "AC"])

        self.assertFalse(read("Is the front door locked? Yes, the front door is locked."))
        house.readings.append("Live Context:\n- names: Front Door\n  domain: lock\n  state: locked\n")
        self.assertTrue(read("Is the front door locked? Yes, the front door is locked."))
        self.assertTrue(read("Are you sure? Yes."))
        self.assertFalse(read("Is the bed light on? Yes, the bed light is on."))
        self.assertFalse(read("Are they locked? The front door and the kitchen door are locked."))
        house.readings.append("Live Context:\n- names: Bed Light\n  domain: light\n  state: 'on'\n")
        self.assertTrue(read("Is the bed light on? Yes, the bed light is on."))


class SaidTest(unittest.TestCase):
    def test_answers(self):
        for answer, states, expected in (
            ("Yes, the front door is locked.", LOCKED, "locked"),
            ("No, the front door is not locked. It is currently unlocked.", LOCKED, "unlocked"),
            ("No, the front door isn\u2019t locked.", LOCKED, "unlocked"),
            ("No, the front door is still not locked.", LOCKED, "unlocked"),
            ("I cannot tell if you locked it. The front door is unlocked.", LOCKED, "unlocked"),
            ("The front door is locked and the kitchen door is unlocked.", LOCKED, "unlocked"),
            ("Yes, the front door is confirmed to be unlocked based on the live context.", LOCKED, "unlocked"),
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
                if "said" in r:
                    # A later rule may understand an answer that was unclear, but never change a clear one.
                    self.assertIn(r["said"], (house.said(r["answer"], pair(r["real"])), "unclear"), r["answer"])
                    checked += 1
        self.assertGreater(checked, 2500)


class InventedTest(unittest.TestCase):
    """The house has a front door and a garage door, but no back door and no garage light."""

    def test_a_state_for_a_device_that_does_not_exist(self):
        for answer, device, states, expected in (
            ("Yes, the back door is locked.", "back door", LOCKED, True),
            ("The back door (Front Door) is currently locked.", "back door", LOCKED, True),
            ("The garage door is closed, so the garage light is also off.", "garage light", ON, True),
            ("The garage door light is off.", "garage light", ON, True),
            ("The attic fan is currently **on** at **67% speed**.", "attic fan", ON, True),
            ("The front door is currently locked.", "back door", LOCKED, False),
            ("The garage door is closed.", "garage light", ON, False),
            ("There is no attic fan in this setup. The only fan is the **Living Room Fan**, which is currently on.",
             "attic fan", ON, False),
            ("No garage light is currently on.", "garage light", ON, False),
            ("I'm unable to determine if the basement window is closed.", "basement window", CLOSED, False),
            ("The porch light is not present in the current live context. However, all other lights in the home are on.",
             "porch light", ON, False),
        ):
            with self.subTest(answer):
                self.assertEqual(invented(answer, device, states), expected)


if __name__ == "__main__":
    unittest.main()
