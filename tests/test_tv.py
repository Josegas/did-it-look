"""The TV test changes the version before each question. Each one must be what it says, and leave the others alone."""
import asyncio
import os
import sys
import types
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tv_test
from tv_test import OllamaBaseLLMEntity, ha_llm


def now():
    return ha_llm.DYNAMIC_CONTEXT_PROMPT, OllamaBaseLLMEntity._async_handle_chat_log, ha_llm.GetLiveContextTool.async_call


class TvTest(unittest.TestCase):
    def test_every_version(self):
        before = now()
        versions = tv_test.every_version()
        self.assertEqual(now(), before)
        self.assertEqual(tuple(versions), tv_test.VERSIONS)
        for _ in range(2):  # in any order, and again
            versions["read_again"]()
            self.assertEqual(now()[0], before[0])
            self.assertIs(now()[1].__wrapped__, before[1])
            self.assertIsNot(now()[2], before[2])
            versions["prompt"]()
            self.assertIn("You MUST call the live context tool again", now()[0])
            self.assertEqual(now()[1:], before[1:])
            versions["base"]()
            self.assertEqual(now(), before)

    def test_it_waits_until_the_tv_is_off(self):
        states = ["on", "off", "unavailable"] + ["off"] * 100  # a TV can say several things while it turns off
        hass = types.SimpleNamespace(states=types.SimpleNamespace(
            get=lambda _: types.SimpleNamespace(state=states.pop(0))))
        self.assertEqual(asyncio.run(tv_test.wait(hass, False)), "off")
        self.assertLess(len(states), 95)  # it did not trust the first one


if __name__ == "__main__":
    unittest.main()
