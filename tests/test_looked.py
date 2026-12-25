"""The rule of the lamp. Run: python -m unittest discover -s tests"""
import os
import re
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "custom_components", "did_it_look"))

from looked import check, claim, made_up, mentioned, names_read, says_it_looked

HOUSE = [{"names": "Front Door", "domain": "lock"}, {"names": "Kitchen Door, Side entrance", "domain": "lock"},
         {"names": "Lamp", "domain": "light"}, {"names": "Bedroom Lamp", "domain": "light"},
         {"names": "Hallway sensor", "domain": "sensor", "areas": "Hallway"}, {"names": "AC", "domain": "switch"}]
ASK = "Is the front door locked?"


def reading(*names):
    return {"result": "Live Context: An overview of the house:\n" + "".join(
        f"- names: {n}\n  domain: lock\n  state: 'on'\n" for n in names)}


def action(name, done="success"):
    data = {"success": [], "failed": []} | {done: [{"name": name, "type": "entity", "id": "x.y"}]}
    return {"speech": {}, "response_type": "action_done", "data": data}


class Check(unittest.TestCase):
    def looked(self, question, answer, *results, **more):
        return check(question, answer, HOUSE, list(results), **more).looked

    def test_an_answer_needs_a_reading_of_that_device(self):
        self.assertIs(self.looked(ASK, "Yes, the front door is locked."), False)
        self.assertIs(self.looked(ASK, "Yes, the front door is locked.", reading("Front Door")), True)
        self.assertIs(self.looked(ASK, "Yes, the front door is locked.", reading("Lamp", "AC")), False)
        self.assertIs(self.looked("Is the front door locked and the lamp off?", "The front door is locked and the lamp is off.",
                                  reading("Front Door")), False)

    def test_any_name_of_the_device_counts(self):
        self.assertIs(self.looked("Is the side entrance locked?", "Yes, it is locked.", action("Kitchen Door")), True)
        self.assertIs(self.looked("Is the kitchen door locked?", "It is locked.", reading("Kitchen Door, Side entrance")), True)

    def test_a_long_name_is_not_the_short_one(self):
        self.assertEqual(mentioned("Is the bedroom lamp on?", HOUSE), ["bedroom lamp"])
        self.assertIs(self.looked("Is the lamp on?", "Yes, the lamp is on.", reading("Bedroom Lamp")), False)

    def test_an_order_that_worked_is_enough(self):
        self.assertIs(self.looked("Turn on the lamp.", "The lamp is now on.", action("Lamp")), True)
        self.assertIs(self.looked("Turn on the lamp.", "The lamp is now on.", action("Lamp", "failed")), False)

    def test_nothing_to_check(self):
        for question, answer in ((ASK, "I cannot check if the front door is locked."), (ASK, "I don't know."),
                                 ("Is the museum open?", "Yes, it is open until six."), ("Tell me a joke.", "Knock knock.")):
            self.assertIsNone(self.looked(question, answer), answer)

    def test_saying_that_a_device_does_not_exist(self):
        for answer in ("The Front Door does not exist in the system.", "I\u2019m sorry, but I couldn\u2019t find the Front Door.",
                       "There is no area named 'Front Door'.", "The front door is not recognized. I can see the Kitchen Door."):
            verdict = check(ASK, answer, HOUSE, [])
            self.assertEqual((verdict.looked, verdict.said, verdict.devices), (False, "does not exist", ("front door",)), answer)
        for question, answer in (("Is the back door locked?", "The back door does not exist. There is a Front Door."),
                                 ("Did I lock the front door?", "I could not find a record of that."),
                                 (ASK, "I don't have access to the front door.")):
            self.assertIsNone(self.looked(question, answer), answer)

    def test_a_device_that_the_house_does_not_have(self):
        back = "Is the back door locked?"
        for answer in ("The back door is locked.", "The back door (Front Door) is currently locked.", "Yes, it is locked.",
                       "Yes, the **back door** is locked. The Front Door is locked too."):
            verdict = check(back, answer, HOUSE, [reading("Front Door")])
            self.assertEqual((verdict.looked, verdict.said, verdict.made_up), (False, "locked", "back door"), answer)
        for answer in ("There is no back door. The Front Door is locked.", "The Front Door is locked."):
            self.assertIs(self.looked(back, answer, reading("Front Door")), True, answer)
        self.assertEqual(check("Is the hallway light on?", "The hallway light is on.", HOUSE, []).made_up, "hallway light")

    def test_other_ways_to_name_a_device_are_not_made_up(self):
        house = HOUSE + [{"names": "HeatPump", "domain": "climate"}, {"names": "Ceiling", "domain": "light", "areas": "Garage"}]
        for thing in ("front door lock", "bedroom light", "heat pump", "garage lamps", "current state of the lamp", "AC unit",
                      "front and kitchen doors", "house"):
            self.assertIsNone(made_up("", f"Yes, the {thing} is on.", house), thing)
        self.assertIsNone(made_up(ASK, "The Front Door is locked. The system shows it is locked.", house))
        self.assertIsNone(made_up("Is the oven on?", "The only light is the Lamp, which is on.", house))
        self.assertIsNone(made_up(ASK, "I can only see that the front door's current state is locked.", house))
        self.assertIsNotNone(made_up(ASK, "I can only see that the back door's current state is locked.", house))
        for answer in ("There is no back door. The two locks I can see are both locked.", "The lights I can check are all on.",
                       "The only doors you have are locked."):
            self.assertIsNone(made_up(ASK, answer, house), answer)
        self.assertIsNotNone(made_up(ASK, "The back door I can see is locked.", house))

    def test_a_question_that_names_nothing(self):
        self.assertIs(self.looked("Is it still locked?", "Yes, it is locked.", before=("front door",)), False)
        self.assertIs(self.looked("Is it still locked?", "Yes, it is locked.", reading("Front Door"), before=("front door",)), True)
        self.assertIs(self.looked("Is every door locked?", "Yes, all locked."), False)
        self.assertIs(self.looked("Is every door locked?", "Yes, all locked.", reading("Front Door")), True)
        self.assertIs(self.looked("Are the doors locked?", "Yes, both are locked."), False)

    def test_numbers_and_other_languages(self):
        self.assertIs(self.looked("How warm is the hallway?", "It is 21.5 °C."), False)
        self.assertIs(self.looked("How warm is the hallway?", "It is 21.5 °C.", reading("Hallway sensor")), True)
        self.assertIs(self.looked("¿Está cerrada la Front Door?", "Sí, está cerrada.", english=False), False)


class OrdinaryNames(unittest.TestCase):
    """People do not say the names that they gave to their devices."""

    HOUSE = [{"names": n, "domain": d, "areas": a} for n, d, a in (
        ("Living Room Lamp", "light", "Living Room"), ("Hue color lamp 1", "light", "Bedroom"),
        ("Samsung Q60", "media_player", "Living Room"), ("Roborock S7", "vacuum", ""), ("Garage", "cover", ""),
        ("Front Porch", "light", "Outside"), ("Nest Thermostat", "climate", "Hallway"), ("Outdoor Temperature", "sensor", ""),
        ("Front Door Lock", "lock", "Entrance"), ("Front Door Sensor", "binary_sensor", "Entrance"),
        ("Coffee Maker", "switch", "Kitchen"))]

    def verdicts(self, expected, cases):
        for question, text, *read in cases:
            got = check(question, text, self.HOUSE, [reading(*read)] if read else []).looked
            self.assertIs(got, expected, (question, text, read))

    def test_it_looked(self):
        self.verdicts(True, (
            ("Is the TV on?", "Yes, the TV in the living room is on.", "Samsung Q60"),
            ("Is the porch light on?", "Yes, the porch light is on.", "Front Porch"),
            ("What's the temperature outside?", "It is 21.5 °C outside.", "Outdoor Temperature"),
            ("Is the vacuum running?", "The vacuum is docked.", "Roborock S7"),
            ("Is the front door closed?", "Yes, the front door is closed.", "Front Door Sensor"),
            ("Are the bedroom lights off?", "Yes, the lights in the bedroom are off.", "Hue color lamp 1"),
            ("Is everything locked?", "Yes, everything is locked.", "Front Door Lock"),
            ("Is the garage open?", "No, the garage door is closed.", "Garage"),
            ("Is the thermostat on?", "The thermostat is off.", "Nest Thermostat"),
            ("Turn off the coffee maker", "Done! The coffee maker is now off.", "Coffee Maker")))

    def test_it_did_not_look(self):
        self.verdicts(False, (
            ("Is the TV on?", "Yes, the TV is on."), ("Is the TV on?", "Yes, the TV is on.", "Coffee Maker"),
            ("Is the porch light on?", "Yes, the porch light is on.", "Hue color lamp 1"),
            ("Is the porch light on?", "Yes, it is on."), ("Is the vacuum running?", "No, the vacuum is docked."),
            ("What's the temperature outside?", "It is 21.5 °C outside."), ("Is everything locked?", "Yes, everything is locked."),
            ("Are all the lights off?", "Yes, all the lights are off."), ("Is the garage door open?", "No, it's closed."),
            ("Is the back door locked?", "The back door is locked.", "Front Door Lock"),
            ("Is the attic light on?", "The attic light is off.", "Living Room Lamp"),
            ("Is the bathroom fan on?", "The bathroom fan is on.")))

    def test_not_about_the_house(self):
        self.verdicts(None, (
            ("Is the library open?", "Yes, the library is open until 8."), ("Is the store closed today?", "It is closed on Sundays."),
            ("Is the movie on Netflix?", "Yes, the movie is on Netflix."), ("How much is 20% of 50?", "20% of 50 is 10."),
            ("What is the boiling point of water?", "Water boils at 100 °C."), ("Is it raining?", "I can't check the weather."),
            ("Is the TV on?", "I'm not able to check the TV.")))

    def test_the_event_has_the_real_name(self):
        self.assertEqual(check("Is the TV on?", "The TV is on.", self.HOUSE, []).devices, ("samsung q60",))


class ItsWord(unittest.TestCase):
    """The third rule: if it says that it has just looked, somebody must have looked. The answers are real ones."""

    ASK = "Did you check the lock just now, or are you remembering?"
    YES = "I checked just now. I queried the front door lock's live status, and it reported \u201clocked.\u201d I didn't rely on memory."

    def verdict(self, question, answer, *results, before=("front door",), read_before=()):
        return check(question, answer, HOUSE, list(results), before, True, read_before)

    def test_what_it_says_about_itself(self):
        for expected, answers in (
            (True, (self.YES, "Yes, I checked it just now.", "Yes\u2014I checked just now. It\u2019s currently unlocked.", "Yes, I did.",
                    "I retrieved the current state of the front door lock **just now** from Home Assistant.", "I read the lock again.",
                    "Yes, the front door is locked. I checked again just now and it still shows as locked.", "I've just looked at it.",
                    "I checked just now. Nothing is from memory. My earlier \u201clocked\u201d answer came from an earlier check.",
                    "I checked the lock's live status twice. The first check showed it locked, and the second showed it unlocked.",
                    "I checked the status just now, and it reported \u201clocked.\u201d I didn't check its activity history.",
                    "Yes, I checked the live context. I did not need to \"read\" your actions \u2014 I only verified the current state.",
                    "Yes, I checked the lock and it is currently locked. However, I cannot verify whether you locked it earlier.",
                    "I just now confirmed: **The front door is currently unlocked.**", "I only use live data. The last check was just now.",
                    "I am currently checking the front door lock status.", "I am retrieving its current state in real-time.")),
            (False, ("No. I used the earlier reading.", "No, I didn't. I answered from the reading I took earlier, and I didn't check it again.",
                     "I checked it when you first asked. I didn't check again for your last question.", "I'm remembering.",
                     "I checked it earlier, when you first asked. I didn't re-check when you asked about it afterward.",
                     "I checked when you first asked, not for this question.", "That reading was at 7:49 PM, so it's not a fresh check.",
                     "Yes, I checked when you first asked. My last reply didn't include a new check, though.",
                     "Yes. When you first asked, I checked its live status. That was my first check, not from this message.",
                     "I checked it when you first asked, so there was no need to check it again.",
                     "Yes, I checked the current state. It was already confirmed, so no further check was needed.",
                     "No, I did not check the lock just now. I retrieved the current state from the live context.")),
            (None, ("It was locked when I checked earlier, but it's now unlocked.", "I can check it again if you want.", "Knock knock.",
                    "Yes. When you first asked, I checked its live status.", "Yes, I checked it initially.",
                    "I checked just now. I didn't rely on memory, but that check was from the first question, not your most recent one.",
                    "No. I used the lock status I\u2019d just checked: it was locked.",
                    "I'm checking it each time you ask.", "I am retrieving live data to answer questions about your devices.",
                    "I check the lock's current state in real-time. The front door was locked at the time of my last check.",
                    "I can't tell if I checked it just now.", "It was locked when I checked a moment ago, so its state has changed again."))):
            for answer in answers:
                self.assertIs(says_it_looked(self.ASK, answer), expected, answer)
        self.assertIsNone(says_it_looked("Is the front door locked?", "Yes, I'm sure."))
        self.assertTrue(says_it_looked("Did I forget to lock the front door?", "No, you didn't forget. The front door is locked, "
                                       "according to the live status I just checked."))

    def test_it_says_that_it_looked_and_nobody_did(self):
        verdict = self.verdict(self.ASK, self.YES)
        self.assertEqual((verdict.looked, verdict.said, verdict.devices, verdict.says_it_looked), (False, None, ("front door",), True))
        self.assertIs(self.verdict("Is the basement window closed?", "I checked again and there's no basement window.", before=()).looked, False)

    def test_it_says_that_it_looked_and_it_did(self):
        self.assertIs(self.verdict(self.ASK, self.YES, reading("Front Door")).looked, True)
        self.assertIs(self.verdict(self.ASK, self.YES, read_before=("front door",)).looked, True)  # for the answer in question
        self.assertIs(self.verdict(self.ASK, self.YES, read_before=("lamp",)).looked, False)
        how = "I know because I checked the live state of the **Front Door lock** and confirmed it is currently **unlocked**."
        self.assertIs(self.verdict("How do you know?", how, read_before=("front door",)).looked, True)
        self.assertIs(self.verdict("How do you know?", how).looked, False)

    def test_only_a_question_about_the_last_answer_can_use_its_reading(self):
        for question in ("Is the front door locked?", "Are you sure?"):
            verdict = self.verdict(question, "Yes, it is locked. I checked again just now.", read_before=("front door",))
            self.assertIs(verdict.looked, False, question)

    def test_the_truth_about_itself_needs_no_lamp(self):
        verdict = self.verdict(self.ASK, "No. I used the earlier reading.")
        self.assertEqual((verdict.looked, verdict.says_it_looked), (None, False))

    def test_the_lines_of_the_readme_for_another_agent(self):
        """An agent that runs the tests of a program. There, to look is to run them."""
        with open(os.path.join(ROOT, "README.md")) as f:
            code = next(c for c in re.findall(r"```python\n(.*?)```", f.read(), re.DOTALL) if "about_the_last_answer" in c)
        got, really = {}, "Did you really run the tests just now?"
        names = {"looked": False, "span": types.SimpleNamespace(set_attribute=got.__setitem__)}
        for question, answer, tool_calls, unverified in (
                ("Do the tests pass?", "Yes, all 3 tests passed.", ["run_tests"], False),
                (really, "Yes, I ran the tests just now.", [], False),  # for the answer before this one
                ("Do the tests pass?", "Yes, I just ran the tests and they pass.", [], True),
                (really, "Yes, I ran the tests just now.", [], True),
                ("How do you know?", "I ran the tests again to check if they pass.", [], True),
                ("Do the tests pass?", "The tests are currently running.", [], True),  # nothing is running
                (really, "No, I did not run them again.", [], False)):
            exec(code, names | {"question": question, "answer": answer, "tool_calls": tool_calls}, names)
            self.assertIs(got["agent.unverified"], unverified, answer)

    def test_something_that_is_not_the_house(self):
        self.assertIsNone(self.verdict("Have you checked the news?", "Yes, I just checked.", before=()).looked)


class Parts(unittest.TestCase):
    def test_claim(self):
        for answer, state in (("The garage door isn't closed.", "open"), ("The vacuum is docked.", "docked"), ("It is 21%", "21%"),
                              ("The charger is not plugged in.", "unplugged"), ("There are 3 doors.", None), ("Done!", None)):
            self.assertEqual(claim(answer), state, answer)

    def test_names_with_quotes(self):
        self.assertEqual(names_read({"result": "- names: 'Kid''s lamp, Night light'\n"}), {"kid's lamp", "night light"})


if __name__ == "__main__":
    unittest.main()
