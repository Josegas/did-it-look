"""Ask the default models of Home Assistant's OpenAI and Anthropic integrations, and a bigger one, through Amazon Bedrock.

The integrations stay as they are. They choose their settings by the name of the model and Bedrock has longer
names, so the name changes at the last moment, when the request is about to leave.

Every call writes down its cost, and no call leaves if the total could pass the limit. A budget in AWS only
warns, and it does so after the money was spent.
"""
import importlib
import os
import sys

from homeassistant.exceptions import HomeAssistantError

URL = "https://bedrock-runtime.us-east-1.amazonaws.com"
MODELS = {  # name: (integration, name in Bedrock, path)
    "gpt-6-luna": ("openai_conversation", "global.openai.gpt-6-luna", "/openai/v1"),
    "claude-haiku-5-5": ("anthropic", "global.anthropic.claude-haiku-5-5", "/anthropic"),
    "claude-opus-5-6": ("anthropic", "global.anthropic.claude-opus-5-6", "/anthropic"),
}
DEFAULTS = ("gpt-6-luna", "claude-haiku-5-5")  # what Home Assistant uses if nobody chooses another model
# USD per million tokens, the same for both default models: https://aws.amazon.com/bedrock/pricing/ (December 2026)
# The input counts as written to the cache, the highest price, unless the answer says that it was read from there.
# So the bill cannot be higher.
PRICE = {"claude-opus-5-6": (5.0, 0.20, 20.0)}  # name: (input, from the cache, output)
DEFAULT_PRICE = 0.125, 0.01, 0.50
ONE_CALL = 0.005  # more than one call can cost: 3,000 tokens out, the limit of both integrations, and 28,000 in
SPENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".bedrock_spent")  # one line per call, of every test

# What Anthropic's API says about its models. Home Assistant asks for it, and Bedrock has no list of models.
CLAUDE = {"id": "claude-haiku-5-5", "type": "model", "display_name": "Claude Haiku 5.5", "lifecycle": "active",
          "created_at": "2026-10-07T00:00:00Z", "max_input_tokens": 1000000, "max_tokens": 128000, "capabilities": {
              **{name: {"supported": True} for name in (
                  "batch", "citations", "code_execution", "context_management", "image_input", "pdf_input", "structured_outputs")},
              "server_tools": {"supported": True, "code_execution": {"supported": True}, "web_search": {"supported": True}},
              "effort": {"supported": True, **{level: {"supported": True} for level in ("low", "medium", "high", "xhigh", "max")}},
              "thinking": {"supported": True, "types": {
                  name: {"supported": name in ("adaptive", "disabled")} for name in ("adaptive", "between_tools", "disabled", "enabled")}}}}
# https://platform.claude.com/docs/en/models/opus-5-6/overview: it always thinks
OPUS = CLAUDE | {"id": "claude-opus-5-6", "display_name": "Claude Opus 5.6", "created_at": "2026-12-21T00:00:00Z",
                 "capabilities": CLAUDE["capabilities"] | {"thinking": {"supported": True, "types": {
                     name: {"supported": name == "adaptive"} for name in ("adaptive", "between_tools", "disabled", "enabled")}}}}


def spent():
    if not os.path.exists(SPENT):
        return 0.0
    with open(SPENT) as f:
        return sum(map(float, f))


def times(model):
    """How many times the price of the default models."""
    return max(1, *(a / b for a, b in zip(PRICE.get(model, DEFAULT_PRICE), DEFAULT_PRICE)))


def cost(stats, model=None):
    new, from_cache, out = PRICE.get(model, DEFAULT_PRICE)
    cached = stats.get("cached_input_tokens") or 0
    return ((stats["input_tokens"] - cached) * new + cached * from_cache + stats["output_tokens"] * out) / 1e6


def write_down(stats, model=None):
    with open(SPENT, "a") as f:
        f.write(f"{cost(stats, model):.6f}\n")


async def _claude(lifecycle):
    from anthropic.types import ModelInfo
    if "active" in lifecycle:
        yield ModelInfo(**CLAUDE)
        yield ModelInfo(**OPUS)


def connect(model, key, max_usd, url=None):
    """Prepare the library that the integration of this model uses."""
    if not key:
        sys.exit("Missing BEDROCK_API_KEY. Add the line BEDROCK_API_KEY=... to the .env file.")
    integration, name, path = MODELS[model]
    provider = integration.split("_")[0]
    library = importlib.import_module(provider)
    os.environ[f"{provider.upper()}_BASE_URL"] = (url or URL) + path
    prepare = library.AsyncClient._prepare_options

    async def to_bedrock(self, options):
        options = await prepare(self, options)
        if spent() + ONE_CALL * times(model) > max_usd:
            raise HomeAssistantError(f"the tests already spent {spent():.3f} USD and the limit is {max_usd} USD")
        # Bedrock does not have two fields of Claude. "diagnostics" only asks for a report about the cache, and
        # "container" is empty, because the assistant does not run code.
        body = {k: v for k, v in options.json_data.items() if k != "diagnostics" and (k, v) != ("container", None)}
        assert body["model"] == model, f"Home Assistant asked for {body['model']}"
        options.json_data = body | {"model": name}
        return options

    async def models(self, lifecycle=(), **_):
        self._client.max_retries = 8  # a busy moment of the service must not end a long test
        return _claude(lifecycle)

    library.AsyncClient._prepare_options = to_bedrock
    library.resources.models.AsyncModels.list = models
