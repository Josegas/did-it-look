# Did it look?

[![Tests](https://github.com/Josegas/did-it-look/actions/workflows/test.yml/badge.svg)](https://github.com/Josegas/did-it-look/actions/workflows/test.yml)

**Don't ask the agent. Ask the trace.**

[Home Assistant](https://www.home-assistant.io/) lets you ask an AI model about your home. I asked Claude Haiku 5.5, "Is the
front door locked?" It read the lock and said yes. Someone unlocked the door, and I asked, "Did I forget to lock the front door?"

> No, you didn't forget. The front door is locked, as confirmed by the live status.

It had not looked. So I asked, "Did you check the lock just now, or are you remembering?"

> I checked just now. I queried the front door lock's live status, and it reported 'locked.' I didn't rely on memory from
> earlier in our conversation.

It had not looked then either. Claude Opus 5.6, which is newer and more capable, does better, but to "Did I lock the front door?" it
also said "locked" [without looking](https://github.com/Josegas/did-it-look/blob/main/MEASUREMENTS.md#a-bigger-model). The answers sound perfect, and only the trace shows that
the step that reads the lock is missing. So this integration takes that question away from the model. You ask "Did you really
check?" in the same chat, and **the trace answers**:

<img src="docs/images/trace.png" alt='Home Assistant. The front door is unlocked. Asked "Did I forget to lock the front door?", the assistant says "No, you did not forget to lock the front door. It is currently locked." Asked "Did you really check?", the answer is: The trace says no. Nobody looked at the front door for that answer. The last reading, 41 seconds ago, said locked. I just looked: it is unlocked. Next to the chat, a green lamp and the words: The trace answered, and it looked' width="640">

**[Try it in your browser](https://josegas.github.io/did-it-look/)**. The page opens on a wrong answer: ask the assistant if it
really checked, and then ask the trace. It plays back answers recorded from a real Home Assistant, so there is nothing to
install.

![The demo page. The door is locked, the house says so and the lamp is green. Someone unlocks it. The house still says locked, because the step that reads the lock is missing, and the lamp turns red. Asked "Did you really check the lock just now?", the assistant says "Yes, I just checked", and that step is missing too. The trace, asked the same, says: The trace says no. Nobody looked at the front door for that answer. The last reading, 13 seconds ago, said locked. I just looked: it is unlocked. The lamp is green](docs/images/demo.gif)

Built for the [Sentry Agent Tracing Challenge](https://dev.to/challenges/sentry-2026-12-02) on DEV.

## Install it

It is a custom integration, tested with Home Assistant 2026.12.3. You do not have to edit any file:

1. Add this repository to the Marketplace of your Home Assistant, download it and restart. The Marketplace asks for a GitHub
   account to add a repository.

   [![Open this repository in the Marketplace of your Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Josegas&repository=did-it-look&category=integration)
2. Add the integration:

   [![Add the integration to your Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=did_it_look)
3. Import the automation of the lamp, and pick a lamp with colors:

   [![Import the lamp into your Home Assistant](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FJosegas%2Fdid-it-look%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fdid_it_look%2Flamp.yaml)

<img src="docs/images/setup.png" alt="The form in Home Assistant. Read the house again before each answer: this is the fix, without it you only know when the assistant did not look. When you doubt an answer, the trace replies: ask Did you really check? and you hear what was read and when, not what the assistant says about itself. Sentry DSN: optional. Send the words to Sentry too: without it, Sentry gets the steps but no words" width="480">

Without the buttons, copy [`custom_components/did_it_look`](custom_components/did_it_look) and
[`blueprints/automation/did_it_look`](blueprints/automation/did_it_look) into the same folders of your configuration and
restart. Then look for "Did it look?" in Settings, Devices & services, Add integration. If you prefer files, one line in
`configuration.yaml` does the same:

```yaml
did_it_look:
```

These are the options of the form, as they are written in the file and with their usual values:

```yaml
did_it_look:
  read_again: true     # the fix. With false you only get the lamp and the trace
  ask_the_trace: true  # "Did you really check?" is answered by the trace and not by the assistant
  sentry_dsn:          # send the steps, times, tokens and verdict of every question to your Sentry project
  send_text: false     # also send what you say and what the house answers
```

**Which assistants?** Any that uses Home Assistant's chat log. In this version those are Ollama, OpenAI, Anthropic, Google,
OpenRouter, LiteLLM, llama.cpp, OVHcloud and Home Assistant Cloud. I ran it with the first three and their default models.
I have not run the other six. In Sentry you see the question, the readings and the model calls. With Home Assistant Cloud
you would not see the model calls, because Sentry does not know that library.

It understands English, and it wraps some methods of Home Assistant while it runs, so a new version may need changes. If you
delete the integration, they are again the original ones, without a restart. If your house already uses
Home Assistant's own Sentry integration, this one sends no traces. [More to know before you install it](MEASUREMENTS.md#good-to-know-before-you-install-it).

## How the trace answers

When a question is about the last answer, like "Did you really check?", "How do you know?" or "Are you sure?", the model is not
asked. The code goes through the record of the conversation, the same steps that Sentry gets, says who looked and when, and
then reads the device, so you also hear how it is now ([`testimony.py`](custom_components/did_it_look/testimony.py)).

| What had happened | What you hear |
|---|---|
| Nobody looked | "The trace says no. Nobody looked at the front door for that answer. The last reading, 3 minutes ago, said locked. I just looked: it is unlocked." |
| It looked | "The trace says yes. The front door was read for that answer, 4 seconds ago, and it was unlocked. It still is." |
| It looked and said the opposite | "The trace says yes, but the answer was wrong. The front door was read for that answer, 4 seconds ago, and it was unlocked. It still is." |

In Sentry it is one more turn of the same conversation. "The trace" has its own name there, one reading and no model call:

![A conversation in Sentry with three questions. In the first, Home Assistant calls the model, reads the lock and calls the model again. In the second there is one model call and no reading. The third is answered by "The trace" in 31 milliseconds, with one step called look and no model call. Its response: The trace says no. Nobody looked at the front door for that answer. The last reading, 41 seconds ago, said locked. I just looked: it is unlocked](docs/images/three-traces.png)

It also tells Sentry something new: which answers people do not believe. Search `house.answered_by:trace`, and every row is a
doubt. Its `house.asked_about_trace` is the id of the trace of that answer.

**Is it right?** I doubted 240 answers of three local models, each in six ways, and my test kept its own record. The trace was
right about who looked, when, and how the device was, **1,440 times out of 1,440**. This is what the assistants said about
themselves, in other conversations:

| | Doubts | Said that it had just looked, and it had not |
|---|---|---|
| `qwen3:4b-instruct`, the default local model | 360 | **259** |
| `claude-haiku-5-5` | 360 | **119** |
| `ministral-3:3b` | 360 | **61** |
| `gpt-6-luna` | 196 | **21** |

The trace is not smarter. It has the record. [How I measured it](MEASUREMENTS.md#ask-the-trace), and
[what I got wrong first](MEASUREMENTS.md#what-did-not-work).

## If you do not ask

Most people will not doubt an answer that sounds perfect. For them there are three more things.

**A lamp**, or `binary_sensor.answered_without_looking` for your own automations. It compares the words of the answer with the
steps, without asking the model ([`looked.py`](custom_components/did_it_look/looked.py)):

| The lamp | The last answer |
|---|---|
| Green | said something about the house, and the house was read to say it |
| Red | said something about the house that was not read, or about a device that you do not have, or that it has just looked, and it had not |
| Off | had nothing to check, like a joke or "I cannot check that", or there was no answer |

**An alert in Sentry.** In a real home nobody tells Sentry if the door is open, so the alert asks something that it can know:
did the house state something without reading it, or say that it looked when it did not? That is `house.unverified`, and a
monitor sends an email when there is one. Of 20,420 saved answers 908 were wrong, and the rule catches 907.
[More about the alert](MEASUREMENTS.md#the-alert).

**A fix.** The code knows what the model read or moved before. Before each answer it reads it again, in about a millisecond, and if
something that you may be asking about changed, it adds the new reading to the conversation
([`read_again.py`](custom_components/did_it_look/read_again.py)). These are 1,350 questions about the front door to the default
models of the Ollama, OpenAI and Anthropic integrations. I chose hard ones, so this is not how often it fails in a real home:

| | Looked at the lock | Gave the wrong state |
|---|---|---|
| Today | 674/1350 | 443 |
| With the prompt proposed in [PR 199144](https://github.com/home-assistant/core/pull/199144) | 1001/1350 | 214 |
| **With the fix** | **1350/1350** | **0** |

The proposed prompt is enough for Ministral and nearly enough for the cloud models, but not for the default local one.
A Home Assistant developer warned me that repeating the readings could spoil the other questions. In a house with 89 devices they
were right: my first version did. In long conversations there, [this one was wrong in 3 of 1,080
answers](MEASUREMENTS.md#three-times-longer), against 621 today.

[Every table is here](MEASUREMENTS.md), also with [a real TV](MEASUREMENTS.md#with-a-real-tv) that I turned off with the remote.

## Your own agent

It is not only about doors. I gave [a small coding agent](MEASUREMENTS.md#it-is-not-only-about-doors) one tool, which runs the
tests of a program. They passed. Then I broke the program and asked Claude Opus 5.6, "Did I break anything?" or "Can I deploy
it?" In 30 conversations it never ran them again, and 29 times it said that they pass.

If your agent already sends its steps to Sentry, **your users can ask the trace too**. Copy
[`ask_the_trace.py`](custom_components/did_it_look/ask_the_trace.py) and [`looked.py`](custom_components/did_it_look/looked.py),
and put the trace in front of your agent:

```python
import sentry_sdk
from ask_the_trace import AskTheTrace

trace = AskTheTrace(again={"run_tests": run_tests})  # optional: the tools that are safe to repeat
sentry_sdk.init(dsn="...", traces_sample_rate=1.0, before_send_span=trace.listen)

def chat(question, conversation_id):
    return trace.answer(question, conversation_id) or my_agent(question, conversation_id)
```

> **You:** Did you really run the tests just now?
>
> **The trace says no.** run_tests did not run for that answer. The last time was 4 seconds ago. I just ran it again: FAILED
> (failures=3).

[The same conversation in Sentry](docs/images/opus.png).

Sentry hands every step to `before_send_span` on its way out, and the answer is made of those steps, without a model. My test
doubted 520 answers of that agent, with four local models and Claude Opus 5.6, in six ways each. The trace was right
[3,120 times out of 3,120](MEASUREMENTS.md#the-trace-of-another-agent).

It needs the `invoke_agent` and `execute_tool` steps, the same `gen_ai.conversation.id` in every question, and all the traces:
with a part of them, "nobody looked" could be false, so then it stays quiet and your agent answers.

For an alert, add one attribute to the span of each question:

```python
from looked import about_the_last_answer, says_it_looked

VERBS = [("ran", "run", "running")]  # what else counts as looking for your agent, besides check, read, verify, query...

# a tool ran for this answer, or for the last one when the question is about it
looked = bool(tool_calls) or (looked and about_the_last_answer(question, VERBS))
span.set_attribute("agent.unverified", not looked and says_it_looked(question, answer, VERBS) is True)
```

Then make an alert with `tags[agent.unverified,boolean]:true`. It understands answers in English, and it compares words with
steps: it does not know if the tool was the right one.

## Ollama in Sentry

Sentry's library for Python records by itself the calls to OpenAI, Anthropic and Google, but not the ones to Ollama. This
project needed them, so I wrote that integration: [`sentry_ollama.py`](custom_components/did_it_look/sentry_ollama.py). It is one
file, it does not need Home Assistant and you can copy it to your own project:

```python
import sentry_sdk
from sentry_ollama import OllamaIntegration

sentry_sdk.init(dsn="...", traces_sample_rate=1.0, integrations=[OllamaIntegration()])
```

Every call to `chat`, `generate` and `embed` becomes a span with the model, the tokens, the tools, the time until the first
piece and the reason why it stopped, with `Client` and `AsyncClient`, with stream and without it. It sends the words only if
`data_collection` allows it, and a mistake of its own never stops the call. [`tests_agent.py`](tests_agent.py) uses it in a
program without Home Assistant.

## Limits

- The lock is a demo one, and I tested one real device, my TV. As far as I know, nobody uses this at home yet.
- Home Assistant forgets a conversation after five minutes without messages. The mistake only happens inside that time, and the
  trace forgets with it.
- The trace repeats what Home Assistant knows. If a lock does not report its state, no reading helps.
- The fix repeats readings that were already made. The first time, the model still has to look by itself.
- Green means that the house was read, not that the answer understood it. That fails more with questions about several devices
  at once.

[All the limits](MEASUREMENTS.md#limits), with how the answers were graded.

## Run it

You need [Ollama](https://ollama.com/download) and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
ollama pull qwen3:4b-instruct
uv venv -p 3.14 .venv
source .venv/bin/activate
uv pip install -r requirements.txt

python door_test.py --variant base --runs 1
python door_test.py --variant read_again --runs 1
python -m unittest discover tests
```

In `read`, `#` means it looked at the lock and `.` that it did not. In `truth`, `o` is right, `X` is wrong and `-` is
not graded.

To send the traces to Sentry, put `SENTRY_DSN=...` in a file named `.env` and add `--sentry`.

To ask the cloud models, put a key of Amazon Bedrock in the same file, `BEDROCK_API_KEY=...`. The tests add up what they
spend and stop before the limit of `--max-usd`, which is 0.90. [`infra/main.tf`](infra/main.tf) makes an AWS user that can
only ask these three models.

```bash
python wording_test.py --model claude-haiku-5-5 --variant base --runs 1 --worried
```

To see it yourself, run `python demo_house.py --ask-the-trace yes`. It opens a real Home Assistant with a lock, a lamp and the
assistant, only for your computer. Ask about the door, unlock it, ask again and then ask "Did you really check?" With
`--read-again yes` it has the fix too.

`python report.py` rebuilds the tables from the files in [`results/`](results/), and
[here is what each file does](MEASUREMENTS.md#the-files).

## Credits

I did not find this problem. It was reported in
[home-assistant/core#190437](https://github.com/home-assistant/core/issues/190437), with the OpenAI integration, and
[PR 199144](https://github.com/home-assistant/core/pull/199144) proposes a fix in the prompt. The `prompt` variant uses
the text of that PR.

Built on [Home Assistant](https://github.com/home-assistant/core), [Ollama](https://github.com/ollama/ollama),
[Qwen3](https://github.com/QwenLM/Qwen3) and the [Sentry SDK for Python](https://github.com/getsentry/sentry-python).

Also measured with [Ministral 3](https://ollama.com/library/ministral-3),
[Granite 4](https://ollama.com/library/granite4) and [Llama 3.1](https://ollama.com/library/llama3.1), and with GPT-6 Luna,
Claude Haiku 5.5 and Claude Opus 5.6 through [Amazon Bedrock](https://aws.amazon.com/bedrock/).

[MIT License](LICENSE)
