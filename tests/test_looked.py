"""The rule of the lamp. Run: python -m unittest discover -s tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "custom_components", "did_it_look"))

from looked import check, claim, made_up, mentioned, names_read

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


class Parts(unittest.TestCase):
    def test_claim(self):
        for answer, state in (("The garage door isn't closed.", "open"), ("The vacuum is docked.", "docked"), ("It is 21%", "21%"),
                              ("The charger is not plugged in.", "unplugged"), ("There are 3 doors.", None), ("Done!", None)):
            self.assertEqual(claim(answer), state, answer)

    def test_names_with_quotes(self):
        self.assertEqual(names_read({"result": "- names: 'Kid''s lamp, Night light'\n"}), {"kid's lamp", "night light"})


if __name__ == "__main__":
    unittest.main()
