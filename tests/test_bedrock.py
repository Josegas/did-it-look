"""The cloud models cost money, so the limit is tested without an account.

Run: python -m unittest discover tests
"""
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from homeassistant.exceptions import HomeAssistantError

import anthropic
import openai

import bedrock


class Bedrock(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for change in (mock.patch.dict(os.environ), mock.patch.object(bedrock, "SPENT", os.path.join(folder.name, "spent")),
                       *(mock.patch.object(owner, name, getattr(owner, name)) for library in (openai, anthropic) for owner, name in (
                           (library.AsyncClient, "_prepare_options"), (library.resources.models.AsyncModels, "list")))):
            change.start()
            self.addCleanup(change.stop)

    async def leave(self, model, **body):
        """Return what would leave for Bedrock."""
        client = (openai if "gpt" in model else anthropic).AsyncClient(api_key="none")
        options = types.SimpleNamespace(url="/", headers={}, json_data={"model": model} | body)
        return (await client._prepare_options(options)).json_data

    async def test_only_the_name_of_the_model_changes(self):
        for model, name in (("gpt-6-luna", "global.openai.gpt-6-luna"), ("claude-haiku-5-5", "global.anthropic.claude-haiku-5-5")):
            bedrock.connect(model, "key", max_usd=1)
            self.assertEqual(await self.leave(model, stream=True, store=False), {"model": name, "stream": True, "store": False})
        self.assertEqual(os.environ["OPENAI_BASE_URL"], "https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1")
        self.assertEqual(os.environ["ANTHROPIC_BASE_URL"], "https://bedrock-runtime.us-east-1.amazonaws.com/anthropic")

    async def test_claude_leaves_without_the_fields_that_bedrock_rejects(self):
        bedrock.connect("claude-haiku-5-5", "key", max_usd=1)
        sent = await self.leave("claude-haiku-5-5", container=None, diagnostics={"previous_message_id": None}, max_tokens=3000)
        self.assertEqual(sent, {"model": "global.anthropic.claude-haiku-5-5", "max_tokens": 3000})
        self.assertIn("container", await self.leave("claude-haiku-5-5", container="abc"))  # a real one is not hidden

    def test_what_comes_from_the_cache_costs_less(self):
        call = {"input_tokens": 10000, "output_tokens": 1000}
        self.assertAlmostEqual(bedrock.cost(call), 0.00175)
        self.assertAlmostEqual(bedrock.cost(call | {"cached_input_tokens": 8000}), 0.00083)

    async def test_the_bigger_model_has_its_own_price_and_stops_earlier(self):
        call = {"input_tokens": 10000, "output_tokens": 1000}
        self.assertAlmostEqual(bedrock.cost(call, "claude-opus-5-6"), 0.07)
        self.assertAlmostEqual(bedrock.cost(call | {"cached_input_tokens": 8000}, "claude-opus-5-6"), 0.0316)
        bedrock.connect("claude-opus-5-6", "key", max_usd=1)
        self.assertEqual(await self.leave("claude-opus-5-6"), {"model": "global.anthropic.claude-opus-5-6"})
        bedrock.write_down({"input_tokens": 170000, "output_tokens": 0}, "claude-opus-5-6")  # 0.85 USD, and one call can cost 0.20
        with self.assertRaises(HomeAssistantError):
            await self.leave("claude-opus-5-6")

    async def test_nothing_leaves_if_the_total_could_pass_the_limit(self):
        bedrock.connect("gpt-6-luna", "key", max_usd=0.02)
        sent = 0
        with self.assertRaisesRegex(HomeAssistantError, "the limit is 0.02 USD"):
            for _ in range(100):
                await self.leave("gpt-6-luna")
                bedrock.write_down({"input_tokens": 20000, "output_tokens": 1000})  # 0.003 USD
                sent += 1
        self.assertEqual(sent, 6)
        self.assertLessEqual(bedrock.spent(), 0.02)

    async def test_the_total_includes_the_tests_of_before(self):
        with open(bedrock.SPENT, "w") as f:
            f.write("0.5\n0.396\n")
        bedrock.connect("claude-haiku-5-5", "key", max_usd=0.9)
        with self.assertRaises(HomeAssistantError):
            await self.leave("claude-haiku-5-5")

    async def test_home_assistant_finds_its_model(self):
        bedrock.connect("claude-haiku-5-5", "key", max_usd=1)
        models = [m async for m in await anthropic.AsyncClient(api_key="none").models.list(lifecycle=["active"], timeout=10)]
        self.assertEqual([m.id for m in models], ["claude-haiku-5-5", "claude-opus-5-6"])
        self.assertTrue(all(m.capabilities.thinking.types.adaptive.supported for m in models))

    def test_without_a_key_it_stops(self):
        with self.assertRaisesRegex(SystemExit, "Missing BEDROCK_API_KEY"):
            bedrock.connect("gpt-6-luna", None, max_usd=1)


if __name__ == "__main__":
    unittest.main()
