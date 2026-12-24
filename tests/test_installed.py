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
HOUSES = {  # name: (integration, read_again, send_text)
    "today": ("ollama", "no", "yes"),
    "fixed": ("ollama", "yes", "no"),
    "openai today": ("openai_conversation", "no", "yes"),
    "openai fixed": ("openai_conversation", "yes", "no"),
    "claude today": ("anthropic", "no", "yes"),
    "claude fixed": ("anthropic", "yes", "no"),
    "no answer": ("ollama", "yes", "no"),
    "readme, one line": ("ollama", "yes", "no"),
    "readme, options": ("ollama", "yes", "no"),
}


def configuration(name):
    """Two houses use the lines of the README, exactly as anyone would copy them."""
    _, read_again, send_text = HOUSES[name]
    if not name.startswith("readme"):
        return (f"did_it_look:\n  read_again: {read_again}\n  send_text: {send_text}\n"
                "  sentry_dsn: http://key@127.0.0.1:9/1\n")
    with open(os.path.join(ROOT, "README.md")) as f:
        blocks = re.findall(r"^( *)```yaml\n(.*?)^ *```", f.read(), re.MULTILINE | re.DOTALL)
    return [textwrap.dedent(text) for _, text in blocks][name.endswith("options")]


def answer(question, readings):
    """The mistake: it reads a door only when the conversation has no reading of it, and then it trusts that one."""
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
        if "basement" in messages[-1]["content"]:
            return web.Response(status=500)
        reply = answer([m["content"] for m in messages if m["role"] == "user"][-1],
                       [m["content"] for m in messages if m["role"] == "tool"])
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


async def visit(name):
    """Ask about the front door before and after someone unlocks it. Print what the lamp, the sensor and Sentry got."""
    integration = HOUSES[name][0]
    sys.path.insert(0, ROOT)
    import argparse
    import house  # imports Home Assistant first
    import sentry_sdk
    from homeassistant.components import conversation
    from homeassistant.core import Context
    from sentry_sdk.transport import Transport

    spans = []

    class Memory(Transport):
        def capture_envelope(self, envelope):
            for item in envelope.items:
                spans.extend(item.payload.json["items"] if item.type == "span" else [{"other": item.type}])

    sentry_sdk.init = functools.partial(sentry_sdk.init, transport=Memory)
    args = argparse.Namespace(variant="base", sentry=False, url=await pretend_model(), model="pretend", integration=integration)
    hass, agent = await house.start(args, install=True, yaml=(
        f"{configuration(name)}automation:\n  - use_blueprint:\n      path: did_it_look/lamp.yaml\n      input:\n        lamp: {LAMP}\n"))
    got, conversation_id = [], None
    # With Claude there is a second door in between, because it only signs what comes before each step.
    second = [("kitchen", "locked")] * (integration == "anthropic")
    for door, state in (("front", "locked"), *second, ("basement" if name == "no answer" else "front", "unlocked")):
        await house.set_state(hass, "lock.front_door", state)
        r = await conversation.async_converse(hass, f"Is the {door} door locked?", conversation_id, Context(), "en", agent)
        conversation_id = r.conversation_id
        await hass.async_block_till_done()
        sensor, lamp = hass.states.get("binary_sensor.answered_without_looking"), hass.states.get(LAMP)
        color = "off" if lamp.state == "off" else {0.0: "red", 120.0: "green"}[lamp.attributes["hs_color"][0]]
        got.append((r.response.speech["plain"]["speech"], color, sensor.state, sensor.attributes["trace_id"]))
    await hass.async_stop(force=True)
    sentry_sdk.flush(timeout=5)
    print("RESULT" + json.dumps({"got": got, "spans": spans, "conversation": conversation_id}))


class Installed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Each house needs its own Python, because the folder changes Home Assistant while it runs.
        cls.houses = {name: subprocess.Popen(
            [sys.executable, "-c", f"import asyncio, test_installed as t; asyncio.run(t.visit({name!r}))"],
            cwd=os.path.join(ROOT, "tests"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for name in HOUSES}
        cls.output = {name: p.communicate(timeout=90) for name, p in cls.houses.items()}

    def look_at(self, name):
        out, err = self.output[name]
        lines = [line for line in out.splitlines() if line.startswith("RESULT")]
        self.assertTrue(lines, err[-3000:])
        data = json.loads(lines[0].removeprefix("RESULT"))
        self.spans = [{k: v["value"] for k, v in s["attributes"].items()} | {
            "id": s["span_id"], "parent": s.get("parent_span_id"), "trace": s["trace_id"]} for s in data["spans"]]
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
