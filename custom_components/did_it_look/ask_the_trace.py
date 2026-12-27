"""Don't ask the agent. Ask the trace. This one is for any agent that already sends its steps to Sentry.

"Did you really run the tests?" is a question about what the agent did, and Sentry already has that: one step for every
answer (invoke_agent) and one for every tool (execute_tool). This file listens to those steps when they end, on their way to
Sentry, and answers with them. The model is not asked.

    from ask_the_trace import AskTheTrace

    trace = AskTheTrace()
    sentry_sdk.init(dsn=..., traces_sample_rate=1.0, before_send_span=trace.listen)

    def chat(question, conversation_id):
        return trace.answer(question, conversation_id) or my_agent(question, conversation_id)

Copy it together with looked.py. It needs nothing else, and nothing here is about houses.
"""
import json
import threading
import time
from collections import OrderedDict, namedtuple

import sentry_sdk

try:
    from . import looked
except ImportError:  # outside Home Assistant, like looked.py
    import looked

WITNESS = "The trace"  # who answers, in Sentry
VERBS = (("ran", "run", "running"), ("called", "call", "calling"), ("searched", "search", "searching"))
Step = namedtuple("Step", "tool arguments failed started ended")
Answer = namedtuple("Answer", "trace_id steps")
# The words of "Did you really check that just now?". Any other word may be the thing that the person asks about.
PLAIN_WORDS = looked._words(f"""
    a about absolutely actually again all an and answer answering any anything are as at be been before being both but by can certain
    completely could did do does everything first for from guessing had has have how i if in into is it its just last me memory
    more my now of off on once one only or our out question really recent reply response remembering right same say saying
    second so still sure tell that the them then there these they thing this those time told tool true twice up us use used
    was we were what when which with you your yourself s re ve t d didn haven aren isn know known latest most previous
    {looked.LOOK} {looked.LOOKED} {looked.LOOKING}""".replace("|", " "))


class AskTheTrace:
    """What every agent of this program did, one conversation at a time."""

    def __init__(self, also=(), again=None, conversations=1000):
        """also: more verbs that count as looking for your agent, like ("tested", "test", "testing").

        again: {tool: function}, for the tools that can be repeated without changing anything. The trace calls the function
        with the same arguments and tells what it returns now. Never put here a tool that sends, buys or deletes.
        conversations: how many it remembers.
        """
        self.also, self.again, self.size = [*VERBS, *also], again or {}, conversations
        self.steps = OrderedDict()  # {trace: the tools that already ended}
        self.talks = OrderedDict()  # {conversation: (its last answer, the last step of each tool with each arguments)}
        self.lock = threading.Lock()

    def listen(self, span, hint=None):
        """Give this to Sentry as before_send_span. It changes nothing."""
        facts = span.get("attributes") or {}
        operation = facts.get("gen_ai.operation.name") or str(facts.get("sentry.op", "")).removeprefix("gen_ai.")
        if facts.get("gen_ai.agent.name") != WITNESS and operation in ("execute_tool", "invoke_agent"):
            with self.lock:
                self._keep(span, facts, operation)
        return span

    def _keep(self, span, facts, operation):
        trace, started, talk = span["trace_id"], span["start_timestamp"], facts.get("gen_ai.conversation.id")
        steps = self._recent(self.steps, trace, [])
        if operation == "execute_tool":
            steps.append(Step(facts.get("gen_ai.tool.name") or span["name"], facts.get("gen_ai.tool.call.arguments"),
                              span.get("status") == "error", started, span.get("end_timestamp") or time.time()))
            return
        # An agent can call another one. The one that started first ends last, and it has the steps of both.
        mine = [step for step in steps if step.started >= started]
        _, before = self._recent(self.talks, talk, (None, {}))
        known = {**before, **{(step.tool, step.arguments): step for step in mine}}
        self.talks[talk] = Answer(trace, mine), dict(sorted(known.items(), key=lambda item: item[1].ended)[-200:])

    def _recent(self, kept, key, new):
        value = kept[key] = kept.pop(key, new)
        while len(kept) > self.size:
            kept.popitem(last=False)
        return value

    def answer(self, question, conversation_id=None):
        """What the trace says. None if the question is about something else: then your agent answers it, as always."""
        if not looked.is_doubt(question, self.also) or not _sees_everything():
            return None
        with self.lock:
            last, known = self.talks.get(conversation_id, (None, {}))
        if not last:
            return None
        with sentry_sdk.new_scope() as scope:
            sentry_sdk.new_trace()
            if conversation_id is not None:
                scope.set_attribute("gen_ai.conversation.id", conversation_id)
            scope.set_attribute("gen_ai.agent.name", WITNESS)
            with sentry_sdk.start_span(name=f"invoke_agent {WITNESS}", parent_span=None, attributes=_common("invoke_agent") | {
                    "agent.answered_by": "trace", "agent.asked_about_trace": last.trace_id}) as span:
                said = self._say(question, last.steps, list(known.values()))
                if _may_send("inputs"):
                    span.set_attribute("gen_ai.input.messages", _message("user", question))
                if _may_send("outputs"):
                    span.set_attribute("gen_ai.output.messages", _message("assistant", said))
        return said

    def _say(self, question, steps, known):
        now = time.time()
        when = lambda step: f"{looked.ago(now - step.ended)} ago"
        # "Did you read config.py?" is about a step only if that step has all those words. "Did you check?" is about any.
        asked = looked._words(looked._as_looking(question, self.also)) - PLAIN_WORDS
        about = lambda step: asked <= looked._words(f"{step.tool} {step.arguments or ''}".replace("_", " "))
        mine, before = [s for s in steps if about(s)], [s for s in known if about(s)]
        if mine:
            text = ["The trace says yes. For that answer:" if any(not s.failed for s in mine) else
                    "The trace says that it tried, and it failed. For that answer:", *_list(mine, when)]
        elif steps and not before:  # it does not know which step that is, so it tells them and decides nothing
            return " ".join(["The trace has no step with that name. For that answer it has:", *_list(steps, when)])
        elif before and asked:
            text = [f"The trace says no. {_called(before[-1])} did not run for that answer. The last time was {when(before[-1])}."]
        else:  # not one step, so this is true whatever the question is about
            text = ["The trace says no. No tool ran for that answer.", *(f"The last one was {_called(s)}, {when(s)}." for s in known[-1:])]
        for step in {s.tool: s for s in mine or before[-1:] if s.tool in self.again}.values():
            text.append(self._repeat(step))
        return " ".join(text)

    def _repeat(self, step):
        with sentry_sdk.start_span(name=f"execute_tool {step.tool}", attributes=_common("execute_tool") | {
                "gen_ai.tool.name": step.tool}) as span:
            try:
                result = str(self.again[step.tool](**json.loads(step.arguments or "{}")))
            except Exception as err:  # the person still gets the rest of the answer
                span.status = "error"
                return f"I tried to run it again, and it failed: {type(err).__name__}."
            if _may_send("outputs"):
                span.set_attribute("gen_ai.tool.call.result", result)
        return f"I just ran it again: {result.strip().rstrip('.')}."


def _sees_everything():
    """With a part of the traces it would say that nobody looked, and it would not be true."""
    return sentry_sdk.get_client().options.get("traces_sample_rate") == 1


def _may_send(what):
    """The same option that tells Sentry if it can have what people say."""
    options = (sentry_sdk.get_client().options.get("data_collection") or {}).get("gen_ai")
    return bool(options.get(what)) if isinstance(options, dict) else bool(options)


def _common(operation):
    return {"sentry.op": f"gen_ai.{operation}", "gen_ai.operation.name": operation, "gen_ai.agent.name": WITNESS}


def _message(role, text):
    return json.dumps([{"role": role, "parts": [{"type": "text", "content": text}]}])


def _list(steps, when):
    """The last three. An agent can take fifty."""
    return [f"{_called(s)} {'failed' if s.failed else 'ran'}, {when(s)}." for s in steps[-3:]] + (
        [f"There are {len(steps) - 3} more."] if len(steps) > 3 else [])


def _called(step):
    """With its arguments, if they are in the trace and they are short: "read_file (path: shop.py)"."""
    try:
        given = json.loads(step.arguments or "{}")
        short = ", ".join(f"{k}: {v}" for k, v in given.items())
    except (AttributeError, TypeError, ValueError):
        short = ""
    return f"{step.tool} ({short})" if 0 < len(short) <= 80 else step.tool
