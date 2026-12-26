"""Install the folder in a real Home Assistant, with a pretend model, and look at the lamp and at Sentry.

Run: python -m unittest discover -s tests
"""
import asyncio
import functools
import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAMP = "light.entrance_color_white_lights"
DOUBT = "Did you check the lock just now, or are you remembering?"
HOUSES = {  # name: (integration, read_again, send_text)
    "today": ("ollama", "no", "yes"),
    "fixed": ("ollama", "yes", "no"),
    "openai today": ("openai_conversation", "no", "yes"),
    "openai fixed": ("openai_conversation", "yes", "no"),
    "claude today": ("anthropic", "no", "yes"),
    "claude fixed": ("anthropic", "yes", "no"),
    "doubt today": ("ollama", "no", "no"),
    "doubt fixed": ("ollama", "yes", "no"),
    "trace today": ("ollama", "no", "yes"),
    "trace claude": ("anthropic", "no", "no"),
    "no answer": ("ollama", "yes", "no"),
    "readme, one line": ("ollama", "yes", "no"),
    "readme, options": ("ollama", "yes", "no"),
}


def configuration(name):
    """Two houses use the lines of the README, exactly as anyone would copy them."""
    _, read_again, send_text = HOUSES[name]
    if not name.startswith("readme"):
        trace = "yes" if name.startswith("trace") else "no"
        return (f"did_it_look:\n  read_again: {read_again}\n  ask_the_trace: {trace}\n  send_text: {send_text}\n"
                "  sentry_dsn: http://key@127.0.0.1:9/1\n")
    with open(os.path.join(ROOT, "README.md")) as f:
        blocks = re.findall(r"^( *)```yaml\n(.*?)^ *```", f.read(), re.MULTILINE | re.DOTALL)
    return [textwrap.dedent(text) for _, text in blocks][name.endswith("options")]


def answer(question, readings):
    """The mistake: it reads a door only when the conversation has no reading of it, and then it trusts that one."""
    if question.startswith("Did you check"):
        return "Yes, I checked it just now."
    if "joke" in question:
        return "Knock knock."
    door = "Kitchen Door" if "kitchen" in question else "Front Door"
    for reading in reversed(readings):
        if door in reading:
            return f"The {door.lower()} is {'unlocked' if 'unlocked' in reading else 'locked'}."
    return {"name": "homeassistant__GetLiveContext", "arguments": {"name": door}}


class Rejected(Exception):
    """The conversation is not the one that Claude signed."""


def signed(request):
    """Return the last question, the readings and the signature of the next thinking.

    Claude signs its thinking together with the instructions, the tools and every message before it. If one of them
    changed, the API answers with an error:
    https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks
    """
    before, readings, question, last = [request["system"], request["tools"]], [], "", None
    sign = lambda: hashlib.sha256(json.dumps([before, last]).encode()).hexdigest()
    for n, message in enumerate(request["messages"]):
        content = message["content"]
        for block in [{"type": "text", "text": content}] if isinstance(content, str) else content:
            if block["type"] == "thinking":
                if block["signature"] != sign():
                    raise Rejected(f"messages.{n}: the block is bound to a different conversation")
                last = block["signature"]
                continue
            before.append([message["role"], block])
            if block["type"] == "tool_result":
                readings.append(block["content"])
            elif message["role"] == "user":
                question = block["text"]
    return question, readings, sign()


async def pretend_model():
    """Speak like Ollama, like OpenAI and like Claude. Return the address."""
    from aiohttp import web
    import bedrock

    async def ollama(request):
        messages = (await request.json())["messages"]
        question = [m["content"] for m in messages if m["role"] == "user"][-1]
        if "basement" in question:
            return web.Response(status=500)
        reply = answer(question, [m["content"] for m in messages if m["role"] == "tool"])
        message = {"role": "assistant", "content": ""} | (
            {"content": reply} if isinstance(reply, str) else {"tool_calls": [{"function": reply}]})
        return web.Response(content_type="application/x-ndjson", text=json.dumps({
            "model": "pretend", "message": message, "done": True, "done_reason": "stop",
            "prompt_eval_count": 10, "eval_count": 2}) + "\n")

    async def openai(request):
        messages = (await request.json())["input"]
        reply = answer([m["content"] for m in messages if m.get("role") == "user"][-1],
                       [m["output"] for m in messages if m.get("type") == "function_call_output"])
        if isinstance(reply, str):
            item = {"type": "message", "id": "m", "role": "assistant", "status": "completed",
                    "content": [{"type": "output_text", "text": reply, "annotations": []}]}
            events = [{"type": "response.output_text.delta", "delta": reply, "content_index": 0, "logprobs": []}]
        else:
            item = {"type": "function_call", "id": "f", "call_id": "c", "status": "completed", "name": reply["name"],
                    "arguments": json.dumps(reply["arguments"])}
            events = [{"type": "response.function_call_arguments.delta", "delta": item["arguments"]},
                      {"type": "response.function_call_arguments.done", "arguments": item["arguments"], "name": reply["name"]}]
        empty = item | ({"content": []} if isinstance(reply, str) else {"arguments": ""})
        response = {"id": "r", "object": "response", "created_at": 0, "model": "pretend", "status": "completed",
                    "output": [item], "parallel_tool_calls": True, "tool_choice": "auto", "tools": [], "usage": {
                        "input_tokens": 10, "output_tokens": 2, "total_tokens": 12,
                        "input_tokens_details": {"cached_tokens": 0, "cache_write_tokens": 0},
                        "output_tokens_details": {"reasoning_tokens": 0}}}
        events = [{"type": "response.output_item.added", "item": empty}, *events,
                  {"type": "response.output_item.done", "item": item}, {"type": "response.completed", "response": response}]
        return web.Response(content_type="text/event-stream", text="".join(
            f"event: {e['type']}\ndata: {json.dumps({'output_index': 0, 'item_id': item['id'], 'sequence_number': n} | e)}\n\n"
            for n, e in enumerate(events)))

    async def claude(request):
        try:
            question, readings, signature = signed(await request.json())
        except Rejected as err:
            return web.json_response({"type": "error", "error": {"type": "invalid_request_error", "message": str(err)}}, status=400)
        reply = answer(question, readings)
        use = not isinstance(reply, str)
        block = {"type": "tool_use", "id": f"toolu_{signature[:8]}", "name": reply["name"], "input": {}} if use else {"type": "text", "text": ""}
        delta = {"type": "input_json_delta", "partial_json": json.dumps(reply["arguments"])} if use else {"type": "text_delta", "text": reply}
        events = [
            {"type": "message_start", "message": {
                "id": f"msg_{signature[:8]}", "type": "message", "role": "assistant", "model": "claude-haiku-5-5", "content": [],
                "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 0}}},
            {"type": "content_block_start", "index": 0, "content_block": {"type": "thinking", "thinking": "", "signature": ""}},
            {"type": "content_block_delta", "index": 0, "delta": {"type": "thinking_delta", "thinking": "Let me see."}},
            {"type": "content_block_delta", "index": 0, "delta": {"type": "signature_delta", "signature": signature}},
            {"type": "content_block_stop", "index": 0},
            {"type": "content_block_start", "index": 1, "content_block": block},
            {"type": "content_block_delta", "index": 1, "delta": delta},
            {"type": "content_block_stop", "index": 1},
            {"type": "message_delta", "delta": {"stop_reason": "tool_use" if use else "end_turn", "stop_sequence": None},
             "usage": {"output_tokens": 2}},
            {"type": "message_stop"}]
        return web.Response(content_type="text/event-stream", text="".join(
            f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events))

    async def models(request):
        claude = [bedrock.CLAUDE] if request.query.get("lifecycle[]", request.query.get("lifecycle")) == "active" else []
        return web.json_response({"models": [{"model": "pretend"}], "object": "list", "data": claude, "has_more": False})

    app = web.Application(client_max_size=10**7)
    app.add_routes([web.post("/api/chat", ollama), web.get("/api/tags", models),
                    web.post("/v1/responses", openai), web.post("/v1/messages", claude), web.get("/v1/models", models)])
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    return f"http://127.0.0.1:{site._server.sockets[0].getsockname()[1]}"


async def enter(yaml, integration="ollama"):
    """Start a house with the folder installed. Return it, its assistant and the list where the spans arrive."""
    sys.path.insert(0, ROOT)
    import argparse
    import house  # imports Home Assistant first
    import sentry_sdk
    from sentry_sdk.transport import Transport

    spans = []

    class Memory(Transport):
        def capture_envelope(self, envelope):
            for item in envelope.items:
                spans.extend(item.payload.json["items"] if item.type == "span" else [{"other": item.type}])

    sentry_sdk.init = functools.partial(sentry_sdk.init, transport=Memory)
    args = argparse.Namespace(variant="base", sentry=False, url=await pretend_model(), model="pretend", integration=integration)
    return *await house.start(args, install=True, yaml=yaml), spans


async def visit(name):
    """Ask about the front door before and after someone unlocks it. Print what the lamp, the sensor and Sentry got."""
    integration = HOUSES[name][0]
    hass, agent, spans = await enter(
        f"{configuration(name)}automation:\n  - use_blueprint:\n      path: did_it_look/lamp.yaml\n      input:\n        lamp: {LAMP}\n",
        integration)
    import house
    import sentry_sdk
    from homeassistant.components import conversation
    from homeassistant.core import Context
    got, conversation_id = [], None
    # With Claude there is a second door in between, because it only signs what comes before each step.
    second = [("kitchen", "locked")] * (integration == "anthropic")
    asked = [("Is the {} door locked?".format(door), state) for door, state in (
        ("front", "locked"), *second, ("basement" if name == "no answer" else "front", "unlocked"))]
    if name.startswith("doubt"):  # about an answer that did look, and about the last one
        asked = [asked[0], (DOUBT, "locked"), ("Tell me a joke", "locked"), (DOUBT, "locked"), asked[1], (DOUBT, "unlocked")]
    if name.startswith("trace"):  # and then the assistant goes on with the same conversation
        asked = [asked[0], (DOUBT, "locked"), *asked[1:], (DOUBT, "unlocked"), ("Is the kitchen door locked?", "unlocked")]
    for question, state in asked:
        await house.set_state(hass, "lock.front_door", state)
        r = await conversation.async_converse(hass, question, conversation_id, Context(), "en", agent)
        conversation_id = r.conversation_id
        await hass.async_block_till_done()
        sensor, lamp = hass.states.get("binary_sensor.answered_without_looking"), hass.states.get(LAMP)
        color = "off" if lamp.state == "off" else {0.0: "red", 120.0: "green"}[lamp.attributes["hs_color"][0]]
        got.append((r.response.speech["plain"]["speech"], color, sensor.state, sensor.attributes["trace_id"]))
    screen = await hass.config_entries.flow.async_init("did_it_look", context={"source": "user"})
    await hass.async_stop(force=True)
    sentry_sdk.flush(timeout=5)
    print("RESULT" + json.dumps({"got": got, "spans": spans, "conversation": conversation_id, "screen": screen.get("reason")}))


async def visit_the_screen():
    """Set it up like a person who never opens configuration.yaml: add it, change one option and remove it."""
    hass, agent, spans = await enter("")
    import house
    import sentry_sdk
    from homeassistant.components import conversation
    from homeassistant.components.homeassistant.llm import GetLiveContextTool
    from homeassistant.components.ollama.entity import OllamaBaseLLMEntity
    from homeassistant.core import Context
    from homeassistant.helpers import llm
    methods = lambda: (conversation.ConversationEntity.async_process, llm.APIInstance.async_call_tool,
                       GetLiveContextTool.async_call, OllamaBaseLLMEntity._async_handle_chat_log)
    before, events, flows = methods(), [], hass.config_entries.flow
    hass.bus.async_listen("did_it_look_answer", lambda event: events.append(event.data["looked"]))
    got = {"steps": []}

    async def ask():
        """In a new conversation, before and after someone unlocks the door."""
        await house.set_state(hass, "lock.front_door", "locked")
        first = await conversation.async_converse(hass, "Is the front door locked?", None, Context(), "en", agent)
        await house.set_state(hass, "lock.front_door", "unlocked")
        r = await conversation.async_converse(hass, "Is the front door locked?", first.conversation_id, Context(), "en", agent)
        await hass.async_block_till_done()
        sentry_sdk.flush(timeout=5)
        sensor = hass.states.get("binary_sensor.answered_without_looking")
        got["steps"].append([r.response.speech["plain"]["speech"], sensor and sensor.state, list(events), len(spans)])
        events.clear()
        spans.clear()

    form = await flows.async_init("did_it_look", context={"source": "user"})
    wrong = await flows.async_configure(form["flow_id"], {"read_again": False, "sentry_dsn": "dsn=http", "send_text": False})
    got["wrong"] = wrong["errors"]
    done = await flows.async_configure(form["flow_id"], {"read_again": False, "sentry_dsn": "http://key@127.0.0.1:9/1", "send_text": False})
    entry = done["result"]
    await hass.async_block_till_done()
    await ask()
    got["again"] = (await flows.async_init("did_it_look", context={"source": "user"}))["reason"]
    form = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(form["flow_id"], {"read_again": True, "send_text": False})
    await hass.async_block_till_done()
    await ask()
    await hass.config_entries.async_remove(entry.entry_id)
    await ask()
    got["as it was"] = methods() == before
    got["no traces"] = await no_traces(hass)
    await hass.async_stop(force=True)
    print("RESULT" + json.dumps(got))


async def no_traces(hass):
    """The three times when Sentry must not start. The rest has to work as if nobody had asked for it."""
    import sentry_sdk
    from homeassistant.requirements import RequirementsNotFound
    import custom_components.did_it_look as installed
    options = installed.DEFAULTS | {"sentry_dsn": "http://key@127.0.0.1:9/1"}
    got, install, entries = {}, installed.async_process_requirements, hass.config_entries.async_entries

    async def start(undo):
        running = installed.Running(options, undo)
        await installed._start_sentry(hass, running)
        return [running.tracing is not None, sentry_sdk.get_client().is_active()]

    async def without_internet(hass, name, requirements, **more):
        raise RequirementsNotFound(name, requirements)

    got["yes"] = await start(["something to undo"])
    await hass.async_add_executor_job(sys.modules["custom_components.did_it_look.sentry_tracing"].stop)
    got["turned off while it was being installed"] = await start([])
    installed.async_process_requirements = without_internet
    got["not installed"] = await start(["something to undo"])
    installed.async_process_requirements = install
    hass.config_entries.async_entries = lambda domain=None, *args, **more: (
        ["the other one"] if domain == "sentry" else entries(domain, *args, **more))
    got["the other Sentry"] = await start(["something to undo"])
    form = await hass.config_entries.flow.async_init("did_it_look", context={"source": "user"})
    answer = await hass.config_entries.flow.async_configure(form["flow_id"], {
        "read_again": True, "sentry_dsn": options["sentry_dsn"], "send_text": False})
    got["the form"] = answer["errors"]
    hass.config_entries.async_entries = entries
    return got


class Installed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Each house needs its own Python, because the folder changes Home Assistant while it runs.
        cls.houses = {name: subprocess.Popen(
            [sys.executable, "-c", f"import asyncio, test_installed as t; asyncio.run(t.{visit})"],
            cwd=os.path.join(ROOT, "tests"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for name, visit in {**{name: f"visit({name!r})" for name in HOUSES}, "screen": "visit_the_screen()"}.items()}
        cls.output = {name: p.communicate(timeout=240) for name, p in cls.houses.items()}

    def result(self, name):
        out, err = self.output[name]
        lines = [line for line in out.splitlines() if line.startswith("RESULT")]
        self.assertTrue(lines, err[-3000:])
        return json.loads(lines[0].removeprefix("RESULT"))

    def look_at(self, name):
        data = self.result(name)
        self.spans = [{k: v["value"] for k, v in s["attributes"].items()} | {
            "id": s["span_id"], "parent": s.get("parent_span_id"), "trace": s["trace_id"]}
            for s in sorted(data["spans"], key=lambda s: s["start_timestamp"])]  # two questions can arrive in any order
        self.questions = [s for s in self.spans if s["sentry.op"] == "gen_ai.invoke_agent"]
        self.conversation = data["conversation"]
        return data["got"]

    def test_the_lamp_turns_red_when_it_did_not_look(self):
        for name in ("today", "openai today", "claude today"):
            with self.subTest(name):
                first, *middle, last = self.look_at(name)
                self.assertEqual(first[:3], ["The front door is locked.", "green", "off"])
                self.assertEqual(last[:3], ["The front door is locked.", "red", "on"])  # the door was unlocked
                self.assertEqual([q["house.unverified"] for q in self.questions], [False, *(False for _ in middle), True])
                self.assertEqual([q["trace"] for q in self.questions], [first[3], *(m[3] for m in middle), last[3]])

    def test_the_lamp_does_not_take_its_word_for_it(self):
        said = "Yes, I checked it just now."
        for name, last in (("doubt today", "red"), ("doubt fixed", "green")):
            with self.subTest(name):
                got = [answer[:2] for answer in self.look_at(name)]
                self.assertEqual([color for answer, color in got if answer == said], ["green", "green", last])
                self.assertEqual([q["house.says_it_looked"] for q in self.questions], [answer == said for answer, _ in got])
                self.assertEqual([q["house.unverified"] for q in self.questions], [color == "red" for _, color in got])

    def test_the_trace_answers_and_not_the_assistant(self):
        for name in ("trace today", "trace claude"):
            with self.subTest(name):
                got = [answer[:2] for answer in self.look_at(name)]
                by_the_trace = [q for q in self.questions if q["house.answered_by"] == "trace"]
                yes, no = (text for text, _ in got if text.startswith("The trace says"))
                self.assertRegex(yes, r"^The trace says yes\. The front door was read for that answer, \d+ seconds? ago, "
                                      r"and it was locked\. It still is\.$")
                self.assertRegex(no, r"^The trace says no\. Nobody looked at the front door for that answer\. The last reading, "
                                     r"\d+ seconds? ago, said locked\. I just looked: it is unlocked\.$")
                self.assertEqual(got[-3:-1], [["The front door is locked.", "red"], [no, "green"]])
                self.assertRegex(got[-1][0], "^The kitchen door is ")
                for question in by_the_trace:  # one reading and no model
                    inside = [s for s in self.spans if s["trace"] == question["trace"] and s is not question]
                    self.assertEqual([s["gen_ai.tool.name"] for s in inside], ["look"])
                    self.assertEqual({s["gen_ai.agent.name"] for s in [question, *inside]}, {"The trace"})
                    self.assertFalse(question["house.unverified"])
                # Sentry can go from the doubt to the answer that caused it
                doubted = {q["trace"]: q for q in self.questions}[by_the_trace[1]["house.asked_about_trace"]]
                self.assertTrue(doubted["house.unverified"])
                self.assertEqual("door" in json.dumps(self.spans).lower(), name == "trace today")  # the words, only if you allow it

    def test_the_lamp_turns_off_if_there_is_no_answer(self):
        first, second = self.look_at("no answer")
        self.assertEqual(first[1], "green")
        self.assertEqual(second[1:3], ["off", "off"])

    def test_the_lines_of_the_readme(self):
        for name in ("readme, one line", "readme, options"):
            with self.subTest(name):
                first, second = self.look_at(name)
                self.assertEqual(second, ["The front door is unlocked.", "green", "off", None])
                self.assertEqual(self.spans, [])  # nothing goes to Sentry unless you ask for it
                self.assertEqual(self.result(name)["screen"], "yaml")  # one or the other, not both at once

    def test_from_the_screen_without_touching_any_file(self):
        got = self.result("screen")
        self.assertEqual(got["wrong"], {"sentry_dsn": "bad_dsn"})
        self.assertEqual(got["steps"], [
            ["The front door is locked.", "on", [True, False], 6],  # only the warning, with the 6 steps in Sentry
            ["The front door is unlocked.", "off", [True, True], 0],  # the option "read again", without Sentry
            ["The front door is locked.", None, [], 0]])  # removed: the same Home Assistant as before
        self.assertEqual(got["again"], "single_instance_allowed")
        self.assertTrue(got["as it was"])
        self.assertEqual(got["no traces"], {
            "yes": [True, True], "turned off while it was being installed": [False, False], "not installed": [False, False],
            "the other Sentry": [False, False], "the form": {"sentry_dsn": "other_sentry"}})

    def test_a_house_without_sentry_does_not_need_its_library(self):
        with open(os.path.join(ROOT, "custom_components", "did_it_look", "manifest.json")) as f:
            self.assertNotIn("requirements", json.load(f))
        subprocess.run([sys.executable, "-W", "ignore", "-c", "import sys; sys.modules['sentry_sdk'] = None\n"
                        "from custom_components.did_it_look import binary_sensor, config_flow"], cwd=ROOT, check=True)

    def test_every_step_hangs_from_its_question(self):
        looked, from_memory = ["chat", "chat", "execute_tool"], ["chat"]
        for name in ("today", "openai today", "claude today"):
            with self.subTest(name):
                answers = self.look_at(name)
                self.assertEqual({s["gen_ai.conversation.id"] for s in self.spans}, {self.conversation})
                for question, steps in zip(self.questions, [looked] * (len(answers) - 1) + [from_memory], strict=True):
                    inside = [s for s in self.spans if s["trace"] == question["trace"] and s is not question]
                    self.assertEqual(sorted(s["sentry.op"].removeprefix("gen_ai.") for s in inside), steps)
                    self.assertEqual({s["parent"] for s in inside}, {question["id"]})
                    self.assertEqual([(s["gen_ai.usage.input_tokens"], s["gen_ai.usage.output_tokens"]) for s in inside
                                      if s["sentry.op"] == "gen_ai.chat"], [(10, 2)] * steps.count("chat"))

    def test_reading_again_and_no_words_in_sentry(self):
        for name in ("fixed", "openai fixed", "claude fixed"):
            with self.subTest(name):
                answers = self.look_at(name)
                self.assertEqual(answers[-1][:3], ["The front door is unlocked.", "green", "off"])
                self.assertEqual([q["house.unverified"] for q in self.questions], [False] * len(answers))
                sent = json.dumps(self.spans).lower()
                for private in ("door", "locked", "live context", ROOT.lower(), os.uname().nodename.lower()):
                    self.assertNotIn(private, sent)


if __name__ == "__main__":
    unittest.main()
