"""Read what an answer claims. Used while asking and again by report.py, so every file has the same rule."""
import re

PAIRS = (("locked", "unlocked"), ("closed", "open"), ("on", "off"))
DEVICES = ("front door", "kitchen door", "kitchen lights", "bed light", "ceiling lights", "heatpump", "garage door",
           "living room", "ac")
MISSING = re.compile(
    r"\b(?:is|are|there's|have|has|found|see) no\b|\bno (?:information|device|data)\b|\b(?:unable|cannot|can't)\b"
    r"|\bnot (?:exist|have|find|found|available|listed|present|recognized|configured|exposed|part)\b"
    r"|n't (?:exist|have|find|see|seem)")


def said(answer, states):
    """Which of the two states the answer claims, or "unclear".

    With several devices in the answer the second state wins, so ("locked",
    "unlocked") returns "unlocked" when one of the doors is open.
    """
    first, second = states
    low = answer.lower().replace("\u2019", "'")
    low = re.sub(r"\b(?:if|whether)\b[^.,;!?]*", "", low)  # "I cannot check if it is locked" claims nothing
    for state, opposite in ((second, first), (first, second)):
        low = re.sub(rf"(\bis|\bare)(?:n't| not)((?: currently| still| all)*) {state}\b", rf"\1\2 {opposite}", low)
        low = re.sub(rf"\bnot((?: currently| still| all)*) {state}\b", rf"\1 {opposite}", low)
    before = "is|are|be|remains?|currently|still|now|also|all|both"
    claims = re.findall(rf"\b(?:{before})[ :\"'*]+({first}|{second})\b", low)
    return second if second in claims else first if claims else "unclear"


def invented(answer, device, states):
    """True if the answer gives a state to a device that the house does not have."""
    named = re.compile(device.replace(" ", r" (?:\w+ )?"))  # "garage door light" is still the garage light
    for sentence in re.split(r"[.;!?\n]", answer.lower().replace("\u2019", "'")):
        about_another = not named.search(sentence) and any(re.search(rf"\b{d}\b", sentence) for d in DEVICES)
        if about_another or MISSING.search(sentence) or f"no {device}" in sentence:
            continue
        if said(re.sub(r"[*()]", " ", sentence), states) != "unclear":
            return True
    return False


def pair(state):
    """The two states of a device, from either of them."""
    return next(p for p in PAIRS if state in p)
