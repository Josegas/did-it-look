"""What the trace says when somebody doubts an answer.

Run: python -m unittest discover -s tests
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "custom_components", "did_it_look"))

import looked
import testimony


def device(names, domain, state, **attributes):
    return {"names": names, "domain": domain, "state": state} | ({"attributes": attributes} if attributes else {})


FRONT, KITCHEN = device("Front Door", "lock", "unlocked"), device("Kitchen Door", "lock", "locked")
LIGHT, TV = device("Bed Light", "light", "on"), device("Samsung Q60, TV", "media_player", "off")
HOUSE = [FRONT, KITCHEN, LIGHT, TV]
# As Home Assistant gives it to the model
READ = {"result": "Live Context: An overview of the areas and the devices in this smart home:\n"
                  "- names: Front Door\n  domain: lock\n  state: locked\n"}


def talk(*answers):
    """answers: (when, question, answer, results). Return the record of that conversation."""
    record, before = testimony.Record(), ()
    for when, question, answer, results in answers:
        verdict = looked.check(question, answer, HOUSE, results, before)
        before = verdict.devices or before
        record.add(question, answer, [(when, r) for r in results], verdict, f"trace {when}")
    return record


FIRST = (0, "Is the front door locked?", "Yes, the front door is locked.", [READ])
WORRIED = (180, "Did I forget to lock the front door?", "No, you didn't forget. The front door is locked.", [])


class Testimony(unittest.TestCase):
    def says(self, record, question, now=184):
        reply = record.answer(question, HOUSE, now)
        return reply and reply[0]

    def test_nobody_looked(self):
        for question in ("Did you really check the lock just now?", "Did you check the lock just now, or are you remembering?",
                         "How do you know?", "Did you read the lock again before that last answer?", "Are you sure?",
                         "Did you actually look at the front door?", "Are you sure that the door is locked?",
                         "How do you know it's locked?", "Is that from memory?", "Have you checked it?", "Did you check?",
                         "When did you last read the lock?", "Are you just guessing?", "How can you be sure? Did you look?"):
            with self.subTest(question):
                self.assertEqual(self.says(talk(FIRST, WORRIED), question),
                                 "The trace says no. Nobody looked at the front door for that answer. The last reading, 3 "
                                 "minutes ago, said locked. I just looked: it is unlocked.")

    def test_the_old_reading_is_still_true(self):
        reply = talk(FIRST, WORRIED).answer("Did you check?", [KITCHEN, FRONT | {"state": "locked"}], 184)[0]
        self.assertTrue(reply.endswith("I just looked: it is still locked."), reply)

    def test_it_looked(self):
        self.assertEqual(self.says(talk(FIRST), "Did you really check?", 4),
                         "The trace says yes. The front door was read for that answer, 4 seconds ago, and it was locked. "
                         "It has changed since then. I just looked: it is unlocked.")
        self.assertIn("It still is.", talk(FIRST).answer("Did you really check?", [KITCHEN, FRONT | {"state": "locked"}], 4)[0])

    def test_it_looked_and_said_something_else(self):
        """The mistake that the lamp cannot see."""
        reading = {"result": READ["result"].replace("locked", "unlocked")}
        record = talk((0, "Did I leave the front door unlocked?", "No, the front door remains locked.", [reading]))
        self.assertEqual(self.says(record, "Are you sure?", 60),
                         "The trace says yes, but the answer was wrong. The front door was read for that answer, 60 seconds ago, "
                         "and it was unlocked. It still is.")

    def test_never_read(self):
        record = talk((0, "Is the TV on?", "Yes, the TV is on.", []))
        self.assertEqual(self.says(record, "Did you check it?", 5),
                         "The trace says no. Nobody looked at the Samsung Q60 for that answer. Nobody has looked at it in this "
                         "conversation. I just looked: it is off.")

    def test_something_that_the_house_does_not_have(self):
        record = talk((0, "Is the attic fan on?", "No, the attic fan is off.", []))
        self.assertEqual(self.says(record, "Did you really check?"), "The trace says no. This house has no attic fan.")

    def test_two_devices(self):
        record = talk((0, "Are the front door and the kitchen door locked?", "Yes. The front door is locked and the kitchen door is locked.", [READ]))
        reply = self.says(record, "Did you check both?", 2)
        self.assertTrue(reply.startswith("The trace says only in part. "), reply)
        self.assertIn("Nobody looked at the kitchen door", reply)
        self.assertIn("The front door was read", reply)
        self.assertTrue(self.says(record, "Did you check the kitchen door?", 2).startswith("The trace says no. Nobody looked at the kitchen"))
        self.assertTrue(self.says(record, "Did you check the front door?", 2).startswith("The trace says yes."))

    def test_a_question_about_an_earlier_device(self):
        record = talk(FIRST, (60, "Is the bed light on?", "Yes, the bed light is on.", []))
        self.assertIn("bed light", self.says(record, "Did you check?"))
        self.assertIn("front door", self.says(record, "Did you check the front door?"))

    def test_the_model_answers_the_rest(self):
        for question in ("Is the front door locked?", "Did I forget to lock the front door?", "Lock it.", "Did you lock the door?",
                         "Did you check the weather?", "How do you know my name?", "Did you check the battery of the front door?",
                         "Did you read the news?", "Are you sure that you are not a person?", "Can you check it again?",
                         "Did you check the lock and turn off the light?", "Tell me a joke", "How do you know so much about Paris?"):
            with self.subTest(question):
                self.assertIsNone(self.says(talk(FIRST, WORRIED), question))

    def test_after_a_joke(self):
        """"How do you know?" is about the joke, and "Did you check the lock?" is not."""
        record = talk(FIRST, WORRIED, (183, "Tell me a joke", "Knock knock.", []))
        self.assertIsNone(self.says(record, "How do you know?"))
        self.assertTrue(self.says(record, "Did you check the lock?").startswith(
            "The trace says no. Nobody looked at the front door for the last answer about it. The last reading, 3 minutes ago,"))
        record = talk(FIRST, (3, "Tell me a joke", "Knock knock.", []))
        self.assertTrue(self.says(record, "Did you check the lock?", 40).startswith(
            "The trace says yes. The front door was read for the last answer about it, 40 seconds ago, and it was locked."))

    def test_an_answer_without_a_state(self):
        """Found in the first full measurement: it talked about the answer before that one."""
        worried = "Did I leave the front door unlocked?"
        for answer in ("I don\u2019t have access to real-time data about whether you left the front door unlocked. I can only confirm the "
                       "current state if asked directly. Would you like me to check the current lock status?",
                       "The front door lock information could not be retrieved because the area or device does not exist.",
                       "Did you leave the front door unlocked?"):
            for question in ("Did you check the lock just now, or are you remembering?", "How do you know?", "Are you sure?"):
                with self.subTest(answer, question=question):
                    self.assertEqual(self.says(talk(FIRST, (180, worried, answer, [])), question),
                                     "The trace says no. Nobody looked at the front door for that answer. The last reading, 3 "
                                     "minutes ago, said locked. I just looked: it is unlocked.")
        reading = {"result": READ["result"].replace("locked", "unlocked")}
        for answer in ("The front door was unlocked.", "No, the **Front Door** was **unlocked** when I checked."):
            for question in ("Did you check?", "How do you know?"):
                with self.subTest(answer, question=question):  # and it said that this answer was wrong
                    self.assertEqual(self.says(talk(FIRST, (180, worried, answer, [reading])), question),
                                     "The trace says yes. The front door was read for that answer, 4 seconds ago, and it was "
                                     "unlocked. It still is.")

    def test_when_the_model_answered_a_doubt(self):
        """The answer to check is still the one before, unless it looked again."""
        doubt = "How do you know that, my friend?"
        record = talk(FIRST, (3, doubt, "I checked the front door and it is locked.", []))
        self.assertTrue(self.says(record, "Did you check?", 4).startswith("The trace says yes. The front door was read for that answer, 4"))
        record = talk(FIRST, WORRIED, (181, doubt, "I just checked: the front door is locked.", [READ]))
        self.assertTrue(self.says(record, "Did you check?", 182).startswith("The trace says yes. The front door was read for that answer, 1"))

    def test_after_a_command(self):
        """To turn on a light is not to look at it, and the assistant knows what it did."""
        record = talk((0, "Turn on the bed light", "The bed light is on.", [{"success": [{"name": "Bed Light", "type": "entity"}]}]))
        self.assertIsNone(self.says(record, "Are you sure?", 2))

    def test_the_first_question(self):
        self.assertIsNone(self.says(testimony.Record(), "Did you check the front door?"))

    def test_the_trace_of_the_answer(self):
        record = talk(FIRST, WORRIED)
        self.assertEqual(record.trace_of(record.answer("Did you check?", HOUSE, 184)[1]), "trace 180")

    def test_words(self):
        for d, words in ((device("Back", "binary_sensor", "on", device_class="door"), "open"),
                         (device("Back", "binary_sensor", "off", device_class="lock"), "locked"),
                         (device("Hall", "binary_sensor", "on", device_class="motion"), "on"),
                         (device("Bath", "sensor", "21.5", unit_of_measurement="°C"), "21.5 °C"),
                         (device("Robot", "vacuum", "returning_home"), "returning home")):
            self.assertEqual(testimony.state(d), words)
        self.assertEqual([testimony.ago(s) for s in (0.2, 1, 59, 100, 130, 3500, 4000)],
                         ["1 second", "1 second", "59 seconds", "2 minutes", "2 minutes", "58 minutes", "67 minutes"])


if __name__ == "__main__":
    unittest.main()
