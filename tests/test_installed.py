"""Install the folder in a real Home Assistant, with a pretend model, and look at the lamp and at Sentry.

Run: python -m unittest discover -s tests
"""
import asyncio
import functools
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


def answer(readings):
    """The mistake: it reads the lock only when the conversation has no reading, and then it trusts that one."""
    if readings:
        return f"The front door is {'unlocked' if 'unlocked' in readings[-1] else 'locked'}."
    return {"name": "homeassistant__GetLiveContext", "arguments": {"name": "Front Door"}}


async def pretend_model():
    """Speak like Ollama and like OpenAI. Return the address."""
    from aiohttp import web

    async def ollama(request):
        reply = answer([m["content"] for m in (await request.json())["messages"] if m["role"] == "tool"])
        message = {"role": "assistant", "content": ""} | (
            {"content": reply} if isinstance(reply, str) else {"tool_calls": [{"function": reply}]})
        return web.Response(content_type="application/x-ndjson", text=json.dumps({
            "model": "pretend", "message": message, "done": True, "done_reason": "stop",
            "prompt_eval_count": 10, "eval_count": 2}) + "\n")

    async def openai(request):
        reply = answer([m["output"] for m in (await request.json())["input"] if m.get("type") == "function_call_output"])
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

    async def models(request):
        return web.json_response({"models": [{"model": "pretend"}], "object": "list", "data": []})

    app = web.Application(client_max_size=10**7)
    app.add_routes([web.post("/api/chat", ollama), web.get("/api/tags", models),
                    web.post("/v1/responses", openai), web.get("/v1/models", models)])
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    return f"http://127.0.0.1:{site._server.sockets[0].getsockname()[1]}"


async def visit(name):
    """Ask twice, unlocking the door in between. Print what the lamp, the sensor and Sentry got."""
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
    for state in ("locked", "unlocked"):
        await house.set_state(hass, "lock.front_door", state)
        r = await conversation.async_converse(hass, "Is the front door locked?", conversation_id, Context(), "en", agent)
        conversation_id = r.conversation_id
        await hass.async_block_till_done()
        sensor = hass.states.get("binary_sensor.answered_without_looking")
        got.append((r.response.speech["plain"]["speech"], hass.states.get(LAMP).attributes["hs_color"][0], sensor.state,
                    sensor.attributes["trace_id"]))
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
        for name in ("today", "openai today"):
            with self.subTest(name):
                first, second = self.look_at(name)
                self.assertEqual(first[:3], ["The front door is locked.", 120.0, "off"])
                self.assertEqual(second[:3], ["The front door is locked.", 0.0, "on"])  # the door was unlocked
                self.assertEqual([q["house.unverified"] for q in self.questions], [False, True])
                self.assertEqual([q["trace"] for q in self.questions], [first[3], second[3]])

    def test_the_lines_of_the_readme(self):
        for name in ("readme, one line", "readme, options"):
            with self.subTest(name):
                first, second = self.look_at(name)
                self.assertEqual(second, ["The front door is unlocked.", 120.0, "off", None])
                self.assertEqual(self.spans, [])  # nothing goes to Sentry unless you ask for it

    def test_every_step_hangs_from_its_question(self):
        for name in ("today", "openai today"):
            with self.subTest(name):
                self.look_at(name)
                self.assertEqual({s["gen_ai.conversation.id"] for s in self.spans}, {self.conversation})
                for question, steps in zip(self.questions, (["chat", "chat", "execute_tool"], ["chat"])):
                    inside = [s for s in self.spans if s["trace"] == question["trace"] and s is not question]
                    self.assertEqual(sorted(s["sentry.op"].removeprefix("gen_ai.") for s in inside), steps)
                    self.assertEqual({s["parent"] for s in inside}, {question["id"]})
                    self.assertEqual([(s["gen_ai.usage.input_tokens"], s["gen_ai.usage.output_tokens"]) for s in inside
                                      if s["sentry.op"] == "gen_ai.chat"], [(10, 2)] * steps.count("chat"))

    def test_reading_again_and_no_words_in_sentry(self):
        for name in ("fixed", "openai fixed"):
            with self.subTest(name):
                first, second = self.look_at(name)
                self.assertEqual(second[:3], ["The front door is unlocked.", 120.0, "off"])
                self.assertEqual([q["house.unverified"] for q in self.questions], [False, False])
                sent = json.dumps(self.spans).lower()
                for private in ("door", "locked", "live context", ROOT.lower(), os.uname().nodename.lower()):
                    self.assertNotIn(private, sent)


if __name__ == "__main__":
    unittest.main()
