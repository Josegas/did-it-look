"""Three ways to stop the model from answering with an old reading of the house.

They work on the list of messages right before it is sent to the model. Earlier
turns that did not get a reading are never touched. That includes a call that
ended in an error: it has no old state, and without it the model repeats the mistake.

  forget  removes the whole earlier turn
  expire  keeps the question and the tool call, marks the result as expired and
          removes the old answer, so there is no old value left to repeat
  recap   removes the earlier turn and reminds the model, next to the new
          question, of what was asked before, but not of what was answered

And one that is not a fix, only an experiment about the cause:

  dated   Home Assistant knows when it took each reading and tells the model what
          time it is now, but it does not tell the model the time of the reading.
          This one does, so the model can know how old it is
"""
import dataclasses
import json

import ollama
from homeassistant.util import dt as dt_util

READ_TOOL = "GetLiveContext"
EXPIRED = json.dumps({"data": None, "error": "Expired. The state may have changed. Call the tool again."})


def _split(messages):
    """Return (system message, earlier turns, turn in progress)."""
    last_user = max(i for i, m in enumerate(messages) if m.role == "user")
    turns = []
    for m in messages[1:last_user]:
        if m.role == "user" or not turns:
            turns.append([])
        turns[-1].append(m)
    return messages[0], turns, messages[last_user:]


def _read_the_house(turn):
    names = [call.function.name for m in turn for call in m.tool_calls or ()]
    results = [m.content or "" for m in turn if m.role == "tool"]  # in the same order as the calls
    return any(READ_TOOL in name and not _failed(result) for name, result in zip(names, results))


def _failed(result):
    try:
        return bool(json.loads(result)["error"])
    except (ValueError, KeyError, TypeError):
        return False


def forget(messages):
    system, turns, current = _split(messages)
    return [system, *(m for t in turns if not _read_the_house(t) for m in t), *current]


def _expire_turn(turn):
    kept, names = [], []
    for m in turn:
        if m.role == "tool":  # results come in the same order as the calls
            is_read = READ_TOOL in (names.pop(0) if names else "")
            kept.append(ollama.Message(role="tool", content=EXPIRED) if is_read else m)
        elif m.role == "assistant" and m.tool_calls:
            names += [call.function.name for call in m.tool_calls]
            kept.append(ollama.Message(role="assistant", tool_calls=m.tool_calls))
        elif m.role == "user":
            kept.append(m)
    return kept


def expire(messages):
    system, turns, current = _split(messages)
    return [system, *(m for t in turns for m in (_expire_turn(t) if _read_the_house(t) else t)), *current]


def recap(messages):
    system, turns, current = _split(messages)
    asked = [t[0].content for t in turns if _read_the_house(t) and t[0].role == "user"]
    if not asked:
        return messages
    note = ("[Earlier in this conversation I asked: " + " ".join(f'"{q}"' for q in dict.fromkeys(asked))
            + " Those answers are not shown because the state of the home may have changed since.]\n\n")
    question = current[0].model_copy(update={"content": note + (current[0].content or "")})
    return [system, *(m for t in turns if not _read_the_house(t) for m in t), question, *current[1:]]


def dated(read_the_house):
    """Wrap the tool. The time has the same format as the clock in the instructions of Home Assistant."""
    async def read(*args):
        result = await read_the_house(*args)
        return dataclasses.replace(result, data={"read_at": dt_util.now().strftime("%H:%M:%S"), **result.data})
    return read
