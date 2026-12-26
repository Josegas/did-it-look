"""Don't ask the agent. Ask the trace.

"Did you really check?" is a question about what the assistant did, and the assistant does not know. It says yes when
it has not looked, and sometimes no when it has. The trace knows, so here the trace answers and the model is not asked.

This file knows nothing about Home Assistant. It gets the same steps that go to Sentry: what was read and when.
"""
import re
import time

import yaml

try:
    from . import looked
except ImportError:  # outside Home Assistant, like looked.py
    import looked

# "Did you really check?" and "How do you know?" are in looked.py, because the lamp needs them too.
SURE = re.compile(r"\b(?:are )?you (?:really |absolutely |completely |100% )?(?:sure|certain)\b")
MEMORY = re.compile(r"\b(?:from memory|(?:are|were) you (?:just |only )?(?:remembering|guessing|assuming))\b")
# With any other word the question may be about something else, like "Did you check the weather?", and the model answers.
PLAIN_WORDS = looked._words(f"""
    a about absolutely actually again all an and answer any are as assuming at be before both by can certain completely could did do for
    from guessing had have how i in is it it's its just last live me memory my now of off on only or our question really
    reading remembering right say saying second so state status sure tell that that's the them then there this time told true
    was we were what when with you your yourself 100 s re ve t didn haven aren isn
    {looked.LOOK} {looked.LOOKED} {looked.LOOKING} know known {looked.STATES}""".replace("|", " "))
OPENINGS = {"door", "garage_door", "opening", "window"}


def is_doubt(question):
    """Is it about how the last answer was made, and not about the house?"""
    low = looked._plain(question)
    return bool(looked.about_the_last_answer(question) or SURE.search(low) or MEMORY.search(low))


def found(result):
    """Every device in what a tool returned, as Home Assistant describes it to the model."""
    if isinstance(result, dict):
        return [result] if "names" in result and "state" in result else [d for v in result.values() for d in found(v)]
    if isinstance(result, (list, tuple)):
        return [d for v in result for d in found(v)]
    if isinstance(result, str) and (start := re.search(r"^- names: ", result, re.MULTILINE)):
        return found(yaml.safe_load(result[start.start():]))
    return []


def state(device):
    """In the words of a person: a sensor in a door is open, not on."""
    more, value = device.get("attributes") or {}, str(device["state"]).lower()
    if device.get("domain") == "binary_sensor" and value in ("on", "off"):
        if more.get("device_class") in OPENINGS:
            return "open" if value == "on" else "closed"
        if more.get("device_class") == "lock":
            return "unlocked" if value == "on" else "locked"
    if unit := more.get("unit_of_measurement"):
        return f"{value} {unit}"
    return value.replace("_", " ")


def called(device):
    """"Front Door" is "the front door", and "Samsung Q60" is "the Samsung Q60"."""
    name = device["names"].split(",")[0].strip()
    if looked._words(name.split()[-1]) & looked.ANY_KIND:
        name = " ".join(w if w.isupper() or not w.isalpha() else w.lower() for w in name.split())
    return f"the {name}"


def ago(seconds):
    unit, size = ("hour", 3600) if seconds >= 5400 else ("minute", 60) if seconds >= 90 else ("second", 1)
    n = max(round(seconds / size), 1)
    return f"{n} {unit}{'s' * (n != 1)}"


class Record:
    """What was read in one conversation, and what the assistant said with it."""

    def __init__(self):
        self.readings = {}  # {name: (state, when)}, only the last one of each device
        self.answers = {}   # {name: (was it read for that answer, what the answer said, the trace)}, the last one of each device
        self.last = ()      # the names in the last answer, also if it gave no state: "I don't have access to the front door"
        self.missing = None  # or the thing that it talked about, and that the house does not have

    def add(self, question, answer, results, verdict, trace_id=None):
        """After every answer of the assistant. results: (when, what a tool returned)."""
        if is_doubt(question) and not results:
            return  # it only talked about its last answer, and that one is still the one to check
        read = set()
        for when, result in results:
            for device in found(result):
                for name in looked._names(device):
                    self.readings[name] = state(device), when
                    read.add(name)
        moved = looked.names_read([result for _, result in results]) - read  # it turned them on or locked them. That is not a reading
        about = verdict.devices if verdict.looked is not None else [  # and not the ones of the question before, after a joke
            n for n in verdict.devices if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", f"{question}\n{answer}".lower())]
        self.last, self.missing = tuple(n for n in about if n not in moved), verdict.made_up
        for name in moved:
            self.answers.pop(name, None)
        one = len(self.last) == 1
        self.answers.update({name: (name in read, verdict.said if one else None, trace_id) for name in self.last})

    def _asked_about(self, question, devices):
        """The devices of the question. None if the model has to answer."""
        words = looked._words(looked._plain(question)) - PLAIN_WORDS
        known = lambda names: [d for d in devices if set(names) & set(looked._names(d))]
        if not words:
            return known(self.last)
        named = [d for d in devices if words <= looked._described(d)]
        for names in (self.last, self.answers):  # "the lock" is the one that we are talking about
            if same := [d for d in named if d in known(names)]:
                return same
        return named if self.answers and len(named) == 1 else None

    def answer(self, question, devices, now=None):
        """What the trace says, and the devices that were read to say it. None if the model has to answer.

        devices: all the devices, with their state in this moment.
        """
        if not is_doubt(question):
            return None
        if self.missing and not looked._words(looked._plain(question)) - PLAIN_WORDS:
            return f"The trace says no. This house has no {self.missing}.", []
        about = self._asked_about(question, devices)
        if not about or len(about) > 4:
            return None
        now = time.monotonic() if now is None else now
        facts = [self._facts(device, now) for device in about]
        looked_at = [read for read, _, _ in facts]
        wrong = any(mistaken for _, mistaken, _ in facts)
        verdict = "no" if not any(looked_at) else "yes, but the answer was wrong" if wrong else \
            "yes" if all(looked_at) else "only in part"
        return " ".join([f"The trace says {verdict}.", *(text for _, _, text in facts)]), about

    def _facts(self, device, now):
        """(was it read for that answer, did the answer say something else, how to say it)"""
        names, live, it = looked._names(device), state(device), called(device)
        read, said, _ = next((self.answers[n] for n in names if n in self.answers), (False, None, None))
        that = "the last answer about it" if {*names} & {*self.answers} and not {*names} & {*self.last} else "that answer"
        old, when = next((self.readings[n] for n in names if n in self.readings), (None, None))
        this_moment = f"I just looked: it is {"still " * (live == old)}{live}." if live not in ("unavailable", "unknown") else \
            "I just looked, and the house cannot tell its state."
        if not read:
            before = f"The last reading, {ago(now - when)} ago, said {old}." if old else \
                "Nobody has looked at it in this conversation."
            return False, False, f"Nobody looked at {it} for {that}. {before} {this_moment}"
        mistaken = said != old and any({said, old} == set(pair) for pair in looked.PAIRS + looked.MORE_PAIRS)
        still = "It still is." if live == old else f"It has changed since then. {this_moment}"
        return True, mistaken, f"{it[0].upper()}{it[1:]} was read for {that}, {ago(now - when)} ago, and it was {old}. {still}"

    def trace_of(self, devices):
        """The trace of the answer that somebody doubts, to find it in Sentry."""
        return next((trace for d in devices for n in looked._names(d) if (trace := self.answers.get(n, (0, 0, None))[2])), None)
