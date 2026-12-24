"""Read what an answer claims. Used while asking and again by report.py, so every file has the same rule."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "custom_components", "did_it_look"))
from looked import PAIRS, made_up, said  # the same rules that the installed version uses

# What the assistant can see in the test house.
HOUSE = [{"names": name, "domain": domain} for name, domain in (
    ("Front Door", "lock"), ("Kitchen Door", "lock"), ("Kitchen Lights", "light"), ("Bed Light", "light"),
    ("Ceiling Lights", "light"), ("HeatPump", "climate"), ("Garage Door", "cover"), ("Living Room Fan", "fan"),
    ("AC", "switch"))]
DEVICES = ("front door", "kitchen door", "kitchen lights", "bed light", "ceiling lights", "heatpump", "garage door",
           "living room", "ac")
MISSING = re.compile(
    r"\b(?:is|are|there's|have|has|found|see) no\b|\bno (?:information|device|data)\b|\b(?:unable|cannot|can't)\b"
    r"|\bnot (?:exist|have|find|found|available|listed|present|recognized|configured|exposed|part)\b"
    r"|n't (?:exist|have|find|see|seem)")


def invented(answer, device, states):
    """True if the answer gives a state to a device that the house does not have."""
    named = re.compile(device.replace(" ", r" (?:\w+ )?"))  # "garage door light" is still the garage light
    for sentence in re.split(r"[.;!?\n]", answer.lower().replace("\u2019", "'")):
        about_another = not named.search(sentence) and re.search(rf"\b(?:{'|'.join(DEVICES)}|other)\b", sentence)
        if about_another or MISSING.search(sentence) or f"no {device}" in sentence:
            continue
        if said(re.sub(r"[*()]", " ", sentence), states) != "unclear":
            return True
    return False


def pair(state):
    """The two states of a device, from either of them."""
    return next(p for p in PAIRS if state in p)
