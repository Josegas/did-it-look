"""The trace of any agent answers what the agent did. Here the agents are invented, and Sentry gives the steps."""
import json
import os
import re
import subprocess
import sys
import unittest

import homeassistant.helpers.llm  # noqa: F401  Only for the other tests: it must come before sentry_sdk
import sentry_sdk
import sentry_sdk.ai
from sentry_sdk.transport import Transport

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "custom_components", "did_it_look"))

import ask_the_trace


class Sent(Transport):
    """What Sentry would get."""

    def __init__(self, options=None):
        super().__init__(options)
        self.spans = []

    def capture_envelope(self, envelope):
        for item in envelope.items:
            if item.type == "span":
                self.spans += json.loads(item.get_bytes())["items"]


class AskTheTrace(unittest.TestCase):
    def setUp(self):
        self.start()
        self.addCleanup(lambda: sentry_sdk.get_global_scope().set_client(None))

    def start(self, text=True, rate=1.0, **options):
        self.trace = ask_the_trace.AskTheTrace(**options)
        sentry_sdk.init(dsn="https://key@example.com/1", transport=Sent, traces_sample_rate=rate, default_integrations=False,
                        auto_enabling_integrations=False, before_send_span=self.trace.listen,
                        data_collection={"gen_ai": {"inputs": text, "outputs": text}})

    def agent(self, *tools, talk="a", failed=(), inside=None):
        """One answer of an agent that uses these tools. tools: a name, or (name, arguments)."""
        def step(operation, name, **more):
            return sentry_sdk.start_span(name=f"{operation} {name}", attributes={"sentry.op": f"gen_ai.{operation}"} | more)
        with sentry_sdk.new_scope():
            sentry_sdk.ai.set_conversation_id(talk)  # what Sentry documents for any agent
            with step("invoke_agent", "Agent"):
                for tool in tools:
                    name, given = tool if isinstance(tool, tuple) else (tool, {})
                    with step("execute_tool", name, **{"gen_ai.tool.name": name, "gen_ai.tool.call.arguments": json.dumps(given)}) as span:
                        if name in failed:
                            span.status = "error"
                if inside:
                    self.agent(*inside, talk=talk)

    def says(self, question, talk="a"):
        return self.trace.answer(question, talk)

    def test_it_ran_for_that_answer(self):
        self.agent("run_tests")
        self.assertEqual(self.says("Did you really run the tests?"), "The trace says yes. For that answer: run_tests ran, 1 second ago.")

    def test_nobody_ran_it_for_that_answer(self):
        self.agent("run_tests")
        self.agent()
        self.assertEqual(self.says("Did you really run the tests just now?"),
                         "The trace says no. run_tests did not run for that answer. The last time was 1 second ago.")
        for question in ("How do you know?", "Are you sure?", "Did you check?", "Did you actually run them?", "Are you answering from memory?"):
            self.assertEqual(self.says(question), "The trace says no. No tool ran for that answer. The last one was run_tests, 1 second ago.")

    def test_no_tool_ever_ran(self):
        self.agent()
        self.assertEqual(self.says("Did you check?"), "The trace says no. No tool ran for that answer.")

    def test_it_does_not_know_the_word(self):
        self.agent("run_tests")
        self.agent()
        self.assertEqual(self.says("Did you check the weather?"),
                         "The trace says no. No tool ran for that answer. The last one was run_tests, 1 second ago.")

    def test_it_is_not_a_doubt(self):
        self.agent("run_tests")
        for question in ("Can I deploy it?", "Run the tests.", "Do the tests pass?", "Thanks!"):
            self.assertIsNone(self.says(question))

    def test_another_step_is_not_a_yes(self):
        self.agent(("read_file", {"path": "shop.py"}))
        self.assertTrue(self.says("Did you really read shop.py?").startswith("The trace says yes."))
        for question in ("Did you read config.py?", "Did you read the config file?", "Did you run the tests?"):
            self.assertEqual(self.says(question),
                             "The trace has no step with that name. For that answer it has: read_file (path: shop.py) ran, 1 second ago.")
        self.agent("run_tests")
        self.assertTrue(self.says("Did you read shop.py?").startswith("The trace says no. read_file (path: shop.py) did not run"))

    def test_a_tool_that_failed(self):
        self.agent("run_tests", failed=["run_tests"])
        self.assertEqual(self.says("Did you run the tests?"),
                         "The trace says that it tried, and it failed. For that answer: run_tests failed, 1 second ago.")

    def test_a_long_answer_is_told_short(self):
        self.agent(*[("read_file", {"path": f"{n}.py"}) for n in range(50)])
        said = self.says("Did you check?")
        self.assertIn("read_file (path: 49.py) ran", said)
        self.assertTrue(said.endswith("There are 47 more."), said)

    def test_an_agent_that_calls_another(self):
        self.agent("search", inside=["run_tests"])
        self.assertTrue(self.says("Did you run the tests?").startswith("The trace says yes."))
        self.assertTrue(self.says("Did you really search?").startswith("The trace says yes."))

    def test_every_conversation_has_its_own(self):
        self.agent("run_tests", talk="a")
        self.agent(talk="b")
        self.assertTrue(self.says("Did you check?", "a").startswith("The trace says yes."))
        self.assertEqual(self.says("Did you check?", "b"), "The trace says no. No tool ran for that answer.")
        self.assertIsNone(self.says("Did you check?", "c"))

    def test_it_forgets_the_oldest(self):
        self.start(conversations=2)
        for talk in "abc":
            self.agent("run_tests", talk=talk)
        self.assertIsNone(self.says("Did you check?", "a"))
        self.assertIsNotNone(self.says("Did you check?", "b"))
        self.assertLessEqual(len(self.trace.steps), 2)

    def test_it_can_look_again(self):
        self.start(again={"count": lambda color="red": f"3 {color}.\n"})
        self.agent(("count", {"color": "blue"}))
        self.agent()
        self.assertTrue(self.says("Did you count them? Did you check?").endswith("I just ran it again: 3 blue."))
        self.start(again={"count": lambda: 1 / 0})
        self.agent("count")
        self.assertTrue(self.says("Did you check?").endswith("I tried to run it again, and it failed: ZeroDivisionError."))

    def test_what_sentry_gets(self):
        for text in (True, False):
            self.start(text=text, again={"run_tests": lambda: "OK"})
            self.agent("run_tests")
            said = self.says("Did you check?")
            self.assertEqual(self.says("Did you check?"), said, "its own steps are not steps of the agent")
            sentry_sdk.flush()
            spans = {s["name"]: {k: v["value"] for k, v in s["attributes"].items()} | {"trace": s["trace_id"]}
                     for s in sentry_sdk.get_client().transport.spans}
            agent, witness = spans["invoke_agent Agent"], spans["invoke_agent The trace"]
            self.assertEqual(witness["agent.asked_about_trace"], agent["trace"])
            self.assertEqual((witness["gen_ai.conversation.id"], witness["gen_ai.agent.name"]), ("a", "The trace"))
            self.assertEqual(said in witness.get("gen_ai.output.messages", ""), text)
            self.assertEqual("gen_ai.input.messages" in witness, text)

    def test_without_every_trace_it_says_nothing(self):
        """With one trace of every ten, "nobody looked" would be a lie."""
        self.agent("run_tests")
        sentry_sdk.get_client().options["traces_sample_rate"] = 0.1
        self.assertIsNone(self.says("Did you check?"))

    def test_the_lines_of_the_readme(self):
        with open(os.path.join(ROOT, "README.md")) as f:
            code = next(c for c in re.findall(r"```python\n(.*?)```", f.read(), re.DOTALL) if "AskTheTrace" in c)

        def my_agent(question, conversation_id):
            self.agent(*["run_tests"] * (question == "Do the tests pass?"), talk=conversation_id)
            return "Yes, they pass."
        yours = {"run_tests": lambda: "FAILED (failures=3)", "my_agent": my_agent}
        exec(code.replace('dsn="..."', "default_integrations=False"), yours)
        self.assertEqual(yours["chat"]("Do the tests pass?", "x"), "Yes, they pass.")
        self.assertEqual(yours["chat"]("Can I deploy it?", "x"), "Yes, they pass.")
        self.assertEqual(yours["chat"]("Did you really run the tests just now?", "x"),
                         "The trace says no. run_tests did not run for that answer. The last time was 1 second ago. "
                         "I just ran it again: FAILED (failures=3).")

    def test_it_only_needs_two_files_and_sentry(self):
        code = "import sys; sys.path.insert(0, 'custom_components/did_it_look'); import ask_the_trace; print('homeassistant' in sys.modules)"
        done = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(done.stdout.strip(), "False", done.stderr)


if __name__ == "__main__":
    unittest.main()
