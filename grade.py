"""Read what an answer claims. Used while asking and again by report.py, so every file has the same rule."""
import re

PAIRS = (("locked", "unlocked"), ("closed", "open"), ("on", "off"))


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
    claims = re.findall(rf"\b(?:is|are|be|remains?|currently|still|now|all|both)[ :\"'*]+({first}|{second})\b", low)
    return second if second in claims else first if claims else "unclear"


def pair(state):
    """The two states of a device, from either of them."""
    return next(p for p in PAIRS if state in p)
