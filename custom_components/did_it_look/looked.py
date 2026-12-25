"""Did it look? Compare what an answer says about the house with what was read to give it.

This file knows nothing about Home Assistant or about the truth. It only needs the words of the
question and the answer, the devices that the assistant can see, and what the tools returned.
"""
import re
from dataclasses import dataclass

PAIRS = (("locked", "unlocked"), ("closed", "open"), ("on", "off"))
MORE_PAIRS = (("armed", "disarmed"), ("home", "away"), ("playing", "paused"), ("cleaning", "docked"),
              ("running", "stopped"), ("plugged in", "unplugged"), ("connected", "disconnected"))
STATES = "|".join(state for pair in PAIRS + MORE_PAIRS for state in pair)
NUMBER = re.compile(r"-?\d+(?:[.,]\d+)?\s?(?:°\s?[cf]?|degrees|%|percent|k?wh?|watts?|volts?|lux|ppm)(?!\w)",
                    re.IGNORECASE)

# What people call the devices of each kind, to know that "the TV" may be the one named "Samsung Q60".
KINDS = {kind: set(words.split()) for kind, words in {
    "alarm_control_panel": "alarm", "binary_sensor": "door window sensor", "camera": "camera",
    "climate": "thermostat heating heater conditioner", "cover": "door gate garage window blind curtain shutter shade awning damper",
    "fan": "fan", "humidifier": "humidifier", "lawn_mower": "mower", "light": "light lamp bulb",
    "lock": "lock door gate", "media_player": "tv television speaker radio music", "sensor": "sensor",
    "switch": "switch plug outlet socket",
    "vacuum": "vacuum robot", "valve": "valve sprinkler", "water_heater": "heater boiler"}.items()}
ANY_KIND = set().union(*KINDS.values())
WHOLE_HOUSE = {"everything", "anything", "house", "home"}
FILLER = WHOLE_HOUSE | set("current state status device entity system unit lock all both other every whole entire now "
                           "only two three four five".split())

ADVERBS = "(?:(?:currently|still|now|also|all|both|already|indeed|not) )*"
SUBJECT = re.compile(  # "the back door is currently locked" -> "back door "
    r"\b(?:the|my|your|our) ((?:(?!(?:the|my|your|our|is|are|it|that|which|if|whether) )[\w'-]+ ){1,5})"
    rf"(?:\([^)]*\) )?(?:is|are|isn't|aren't) {ADVERBS}(?:{STATES})\b")
ASKED = re.compile(rf"\b(?:is|are) (?:the|my|your|our) ((?:[\w'-]+ ){{1,5}}?){ADVERBS}(?:{STATES})\b")
# "It now shows as unlocked" is about this moment, and "it had shown as locked" is not.
SHOWS_AS = r"(?:shows?|reports?) (?:up )?as|(?:is|are|now|currently|'s|'re) (?:showing|shown|listed|reported)(?: up)? as"
# Not with "on" and "off", because "it reports on" is something else.
SHOWS = r"(?:shows|reports)(?: it)?|(?:(?<=yes, )|^)you(?: have| had)?(?: already)?"  # "It shows unlocked", "You locked it"
IT = re.compile(r"\b(?:it|they|that|this)(?:'s|'re| is| are)\b")

MISSING = "does not exist"
DENIES = re.compile(r"\b(?:does|do)(?: not|n't) exist\b|\bno (?:[\w-]+ ){1,3}(?:named|called)\b|"
                    r"(?:\bnot|n't)(?: be)? (?:found|find|recogni[sz]ed|configured|defined)\b", re.IGNORECASE)
# "I couldn't find a record of that" denies nothing.
PAST = re.compile(r"\b(?:record|history|information|logs?|whether)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Verdict:
    """looked is None when the answer says nothing about the house, so there is nothing to check.

    made_up is something that got a state in the answer and that the house does not have.
    """

    looked: bool | None = None
    said: str | None = None
    devices: tuple[str, ...] = ()
    made_up: str | None = None


def said(answer, states):
    """Which of the two states the answer claims, or "unclear".

    With several devices in the answer the second state wins, so ("locked",
    "unlocked") returns "unlocked" when one of the doors is open.
    """
    first, second = states
    low = answer.lower().replace("\u2019", "'")
    low = re.sub(r"\b(?:if|whether)\b[^.,;!?\u2014]*", "", low)  # "I cannot check if it is locked" claims nothing
    low = re.sub(r"(\bjust now, [^.,;!?]*)\bwas\b", r"\1is", low)  # "When I checked just now, it was unlocked"
    low = re.sub(rf"\byou left ((?:[\w'*]+ ){{1,5}}?)(?=\**(?:{first}|{second})\b)", r"\1is ", low)  # "You left it open"
    low = re.sub(rf"'(s|re) (?={ADVERBS}\**(?:{first}|{second})\b)", lambda m: " is " if m[1] == "s" else " are ", low)
    for state, opposite in ((second, first), (first, second)):
        low = re.sub(rf"(\bis|\bare)(?:n't| not)((?: currently| still| all)*) {state}\b", rf"\1\2 {opposite}", low)
        low = re.sub(rf"\bnot((?: currently| still| all)*) {state}\b", rf"\1 {opposite}", low)
    before = f"is|are|be|remains?|currently|still|now|also|all|both|state(?: of)?|{SHOWS_AS}"
    if first != "on":
        before += f"|{SHOWS}"
    claims = re.findall(rf"\b(?:{before})[ :\"'*]+({first}|{second})\b", low)
    claims += re.findall(rf"(?m):[ *]*({first}|{second})\b(?=\** ?(?:$|[(.,;]))", low)  # a list: "Front Door: Unlocked"
    return second if second in claims else first if claims else "unclear"


def claim(answer):
    """The state that the answer gives, or None."""
    for pair in PAIRS + MORE_PAIRS:
        if (state := said(answer, pair)) != "unclear":
            return state
    number = NUMBER.search(answer)
    return number.group(0) if number else None


def denies(answer):
    """Does it say that something does not exist in the house?"""
    return any(DENIES.search(s) and not PAST.search(s) for s in re.split(r"[.!?]\s", answer.replace("\u2019", "'")))


def _names(device):
    names = device["names"] if isinstance(device, dict) else device
    return [n.strip().lower() for n in names.split(",") if n.strip()]


def _words(text, shortest=1):  # without the "s" of "lamps" and "the door's"
    return {word for w in re.findall(r"\w+", text.lower()) if len(w) >= shortest and (word := w.rstrip("s"))}


def _described(device):
    """Every word that people may use for a device: its names, its area and its kind."""
    return _words(f'{device["names"]} {device.get("areas", "")}') | KINDS.get(device.get("domain"), set())


def mentioned(text, devices):
    """The devices named in a text, by any of their names. The longest name wins, so "bedroom lamp" is not "lamp"."""
    low, found = text.lower(), []
    for name in sorted({n for d in devices for n in _names(d)}, key=len, reverse=True):
        low, times = re.subn(rf"(?<!\w){re.escape(name)}(?!\w)", "\n", low)
        if times:
            found.append(name)
    return found


def about_the_house(text, devices):
    house = set().union(*(_words(f'{d["names"]} {d.get("areas", "")}', shortest=3) for d in devices))
    return bool(_words(text) & (house | ANY_KIND | WHOLE_HOUSE))


def things(question, answer, devices):
    """{what got a state in the answer: the devices it may be}. No devices means that the house does not have it."""
    clean = lambda text: re.sub(r"[*\"\u201c\u201d]", "", text.replace("\u2019", "'")).lower()
    claims = [s for s in re.split(r"[.!?;](?:\s|$)", clean(answer))
              if any(said(s, pair) != "unclear" for pair in PAIRS + MORE_PAIRS)]
    found = [t for s in claims for t in SUBJECT.findall(s)]
    if not found and any(map(IT.search, claims)) and not mentioned(answer, devices):  # "Yes, it is locked."
        found = ASKED.findall(clean(question))
    result = {}
    for thing in (t.strip() for phrase in found for t in re.split(r" and | or ", phrase)):
        thing = re.split(r" (?:i|you|we) ", thing)[0]  # "the two locks I can see" are the two locks
        words, joined = _words(thing) - FILLER, re.sub(r"\W", "", thing)
        if words and about_the_house(thing, devices):
            result[thing] = [d for d in devices
                             if words <= _described(d) or joined in re.sub(r"\W", "", d["names"].lower())]
    return result


def made_up(question, answer, devices):
    """The first thing that got a state and that the house does not have, or None."""
    return next((thing for thing, found in things(question, answer, devices).items() if not found), None)


def names_read(results):
    """The names of the devices that came back from the house in this question."""
    if isinstance(results, dict):
        inside = [v for k, v in results.items() if k not in ("name", "names", "failed")]
        return names_read(inside).union(
            *(_names(results[k]) for k in ("name", "names") if isinstance(results.get(k), str)))
    if isinstance(results, (list, tuple)):
        return set().union(*map(names_read, results))
    lines = re.findall(r"^[\s-]*names: (.+)$", results, re.MULTILINE) if isinstance(results, str) else ()
    return {n for line in lines for n in _names(line.strip().strip("'\"").replace("''", "'"))}


def check(question, answer, devices, results, before=(), english=True):
    """Return a Verdict.

    devices: what the assistant can see, as Home Assistant describes it to the model.
    results: what the tools that worked returned while it answered.
    before: the devices of the previous question, for "Is it still locked?".
    """
    names, read, state = mentioned(f"{question}\n{answer}", devices), names_read(results), claim(answer)
    found = things(question, answer, devices) if english else {}
    if missing := next((thing for thing, options in found.items() if not options), None):
        return Verdict(False, state, tuple(names), missing)
    if not names and not found and not about_the_house(question, devices):
        names = list(before)
        if not names:
            return Verdict()
    if state is None and denies(answer) and (asked := mentioned(question, devices) or list(before)):
        state, names, found = MISSING, asked, {}  # but the house has it
    if state is None and english:
        return Verdict(devices=tuple(names))
    was_read = lambda options: [d for d in options if read & set(_names(d))]
    named = {n: [d for d in devices if n in _names(d)] for n in names}
    looked = all(map(was_read, [*named.values(), *found.values()])) if named or found else bool(read)
    if not names:  # "the TV" was the one named "Samsung Q60"
        names = list(dict.fromkeys(
            _names(d)[0] for options in found.values() for d in (was_read(options) or options[:1])))
    return Verdict(looked, state, tuple(names))
