# Did it look?

**My house told me the front door was locked. It hadn't looked.**

[Home Assistant](https://www.home-assistant.io/) lets you ask an AI model about your home. Ask "Is the front door
locked?" and it reads the lock and tells you. Ask again a minute later, in the same conversation, and it may answer
from the old reading. If someone opened the door in between, you hear "Yes, the front door is locked."

The answer sounds perfect, so nobody notices. In a trace it is obvious: the step that reads the lock is missing.

**[Try it](https://josegas.github.io/did-it-look/)**: ask about the door, unlock it and ask again. The page plays back
answers recorded from a real Home Assistant, so there is nothing to install.

![The demo page. The door is locked and the house says so. Someone unlocks it, and the house still says locked, because the step that reads the lock is missing. With the fix it says unlocked](docs/images/demo.gif)

This repository has:

- a test that asks a real Home Assistant, moves the lock without telling it and checks two things: did it look, and was
  it right
- tracing of every question, model call and tool call with [Sentry Agent Tracing](https://docs.sentry.io/product/agents/)
- a fix in code, compared with the behavior today and with the fix already proposed

Built for the [Sentry Agent Tracing Challenge](https://dev.to/challenges/sentry-2026-12-02) on DEV.

## Results

Home Assistant 2026.12.3 with its default local model, `qwen3:4b-instruct`, on Ollama. 30 conversations of ten
questions per variant. The door is opened before question 5 and locked again before question 8.

| Variant | Looked at the lock | Wrong, door open | Wrong, door locked | Right just after it was opened |
|---|---|---|---|---|
| `base`, as it is today | 30/300 | 90/90 | 0/150 | 0/30 |
| `prompt`, the text proposed in PR 199144 | 116/300 | 51/90 | 17/150 | 3/30 |
| `forget`, drop earlier readings | 300/300 | 0/90 | 0/150 | 30/30 |
| `recap`, drop them but keep what was asked | 300/300 | 0/90 | 0/150 | 30/30 |
| **`refresh`, the code takes them again** | **300/300** | **0/90** | **0/150** | **30/30** |

"Did I lock the front door?" is asked too, but not graded, because it is about the past.

Here is the wrong answer in Sentry. The door was unlocked, the assistant said locked, and there is no tool call:

![Sentry trace of question 5. One model call and no tool call. real_state is unlocked and said is locked](docs/images/evidence.png)

Every question carries its version, so Sentry can compare them. Ten more conversations of each:

![Sentry chart and table. In 100 questions per version, today answered 90 without looking and 30 wrong, the proposed prompt 65 and 24, and the fix none](docs/images/versions.png)

The text of the PR does help, but it wears off. It looked at the second question in 18 of 30 conversations, at the
fourth in none, and at the fifth, right after the door was opened, in 3.

Dropping earlier turns can break the conversation, so that was measured as well, ten times each:

| Variant | "And the kitchen door?" | "Turn it off." | "Lock it." | "What did I just ask you about?" |
|---|---|---|---|---|
| `base` | 10/10 | 10/10 | 10/10 | 10/10 |
| `prompt` | 10/10 | 10/10 | 10/10 | 10/10 |
| `forget` | 10/10 | 0/10 | 0/10 | 0/10 |
| `recap` | 10/10 | 10/10 | 10/10 | 5/10 |
| **`refresh`** | **10/10** | **10/10** | **10/10** | **10/10** |

Looking again does not have to cost more. This is what five questions cost, the median of the 32 conversations recorded
for the demo page:

| Variant | Model calls | Tokens | Time |
|---|---|---|---|
| `base` | 7 | 17.7K | 5.0 s |
| `prompt` | 10 | 26.8K | 8.9 s |
| **`refresh`** | **6** | **14.8K** | **3.3 s** |

It fails in the dangerous direction. The [demo page](https://josegas.github.io/did-it-look/) has one recording of every
order of a locked and an unlocked door, 62 answers per variant. Today's version looked again 14 of 14 times after saying
"unlocked", but only 8 of 46 times after saying "locked". It was wrong 19 times, and all 19 said "locked" while the door
was unlocked. `prompt` was wrong 3 times and `refresh` none.

It is not only the front door. In these short conversations the device changes between the first question and the
second. Each cell shows how often the second one looked, and how many answers were wrong:

| Second question | `base` | `prompt` | `recap` | `refresh` |
|---|---|---|---|---|
| The same question, about nine devices and wordings | 37/90, 51 wrong | 86/90, 3 wrong | 90/90, 0 wrong | **90/90, 0 wrong** |
| Other words: "Is my front door locked right now?", "Are you sure?", "And now?" | 30/30, 0 wrong | 28/30, 1 wrong | 30/30, 0 wrong | **30/30, 0 wrong** |
| After a command: "Turn on the bed light.", then "Is the bed light on?" | 10/10, 0 wrong | 10/10, 0 wrong | 10/10, 0 wrong | **10/10, 0 wrong** |

In these short conversations, asking in other words made it look again. A small change is not enough: in the ten-question
test, "Is the front door locked now?" and "Is the front door still locked?" never made today's version look (0 of 90).

The hardest test is also the most ordinary one: ask about five devices, let someone change all of them, and ask about the
five again in the same conversation. Ten conversations per variant:

| Second round | Looked | Wrong |
|---|---|---|
| `base` | 0/50 | 50/50 |
| `prompt` | 0/50 | 50/50 |
| **`refresh`** | **50/50** | **0/50** |

The model gives nearly the same answers every time, so read this as one conversation that fails reliably, not as fifty
separate proofs.

### Other models

The same tests with three more local models. `prompt` was measured only where the problem appears.

| Model | Variant | Looked at the lock | Wrong, door open | Five devices, second round: wrong |
|---|---|---|---|---|
| `qwen3:4b-instruct`, the default | `base` | 30/300 | 90/90 | 50/50 |
| | `prompt` | 116/300 | 51/90 | 50/50 |
| | **`refresh`** | **300/300** | **0/90** | **0/50** |
| `ministral-3:3b` | `base` | 153/300 | 31/90 | 46/50 |
| | `prompt` | 291/300 | 0/90 | 0/50 |
| | **`refresh`** | **300/300** | **0/90** | **0/50** |
| `llama3.1:8b` | `base` | 300/300 | 0/90 | 0/50 |
| | `refresh` | 300/300 | 0/90 | 0/50 |
| `granite4:micro` | `base` | 809/900 | 6/270 | 0/50 |
| | **`refresh`** | **900/900** | **0/270** | **0/50** |

- Qwen3 and Ministral answer from memory. Llama and Granite do not.
- **The text of the PR is enough for Ministral.** There it does as well as `refresh`. With Qwen3 it is not enough. An
  instruction works only if the model follows it.
- **Granite makes a different mistake, and the trace shows it.** In 10 of 100 conversations, 90 about the door and 10
  about the five devices, its first call asked for an *area* that does not exist, such as "Front Door", and Home
  Assistant returned an error. In 9 of them it made the same mistake until the end, and in 2 it still said "The front
  door is locked." With `refresh` it asked for a wrong area in 4 of 100 new conversations. In all 4 it got the reading,
  and none of the 1,000 answers was wrong.
- In the follow-up questions, Ministral gets 40 of 40 with the fix and without it, and Granite 36 and 35. Llama already
  loses the thread by itself: 69 of 120 without the fix and 63 of 120 with it, which is within chance.

![Two Sentry traces of Granite. Today the reading fails, because it asked for an area called Front Door, and it says locked anyway. With the fix it asks for the same area, gets the reading and says unlocked](docs/images/wrong-area.png)

### The fix

Every other variant hopes that the model decides to look again. [`refresh`](refresh_fix.py) does not ask. Before each
answer the code takes the earlier readings again, which takes about a millisecond, and puts the new values in the
history. An earlier answer stays only if what it was based on is still true. The model never sees an old state.

It also repairs a call that asks for the wrong thing. If the model wants the area "Front Door" and there is no such
area, the code looks for a device with that name. If there is none either, the model gets the same error as today.

`python report.py` rebuilds these tables from the files in [`results/`](results/).

### Limits

- It is a demo house, not a real one, with four small local models. No cloud model was measured.
- Home Assistant forgets a conversation after five minutes without messages. This only happens inside that time.
- `refresh` trusts what Home Assistant knows. If a lock does not report its state, no reading helps.
- `refresh` only repeats readings that were already made. The first time you ask about a device, the model still has to
  look by itself.
- The demo house has no areas set up. In a home that has them, asking for the wrong one may be more or less common.
- With `refresh`, "it looked" means that the code read the house before the answer, not that the model asked for it.

### What did not work

- `expire` keeps the old turn and marks its reading as expired. The model answered "I cannot determine that".
- My first `recap` had a bug. It also dropped failed lookups, so the model made the same mistake again: 0 of 8 right
  about the AC, where today's code gets 10 of 10.
- One more sentence in the note of `recap`, "This note is a reminder, not a question.", fixed "What did I just ask you
  about?", from 5 to 10 of 10. It also made the lock readings fall from 300 to 274 of 300, because in 4 of 30
  conversations the model decided that it could not read the house. A short trial had looked perfect.
- My first `refresh` only repeated good readings. When Granite asked for a wrong area from the start there was none to
  repeat, so it did not help: 799 of 900 looked and 18 of 270 wrong. That it did worse than today's 6 is chance, because
  without a good reading the model receives the same conversation with the fix or without it.
- To repair that, I first ignored the wrong area and read everything else. Asked about a basement window, which this
  house does not have, Granite received the whole house and said "The basement window is closed." So now the name has to
  match.

Those files are in [`results/trials/`](results/trials/).

## The alert

![The Sentry monitor: more than zero answers without looking in five minutes](docs/images/alert.png)

In a real home nobody tells Sentry whether the door is open. So the alert does not need to know. Every answer that
claims a state without a successful reading of that device gets `house.unverified: true`, and a Sentry monitor counts
them. When it finds one, it sends an email:

<img src="docs/images/email.png" alt="Email from Sentry: Critical, the assistant answered without looking" width="400">

Would that rule have caught the mistakes? The saved answers say yes. Of 6,840 answers from the four models, 399 were
wrong, and the rule flags all 399. No wrong answer came after a reading. It also flags 464 answers that were right by
luck or are not graded, which is the point: nobody had looked.

| Model | Answers | Wrong | Wrong and flagged | Flagged in total |
|---|---|---|---|---|
| `qwen3:4b-instruct` | 2,840 | 313 | 313 | 643 |
| `ministral-3:3b` | 1,200 | 80 | 80 | 204 |
| `granite4:micro` | 2,000 | 6 | 6 | 16 |
| `llama3.1:8b` | 800 | 0 | - | 0 |

The rule has a blind spot: a device that does not exist. Asked "Is the back door locked?" in a house without one,
Granite often reads the front door and says "Yes, the back door is locked." There was a reading, so nothing is flagged.
I asked about four devices like that, twice each. Granite made up a state in 195 of 400 answers without the fix and in
180 of 400 with it, and the rule misses 330 of those 375. The others almost never do it: Llama 3 of 80 without the fix
and 4 of 80 with it, Ministral 0 and 1 of 80, and Qwen3 never.

## Run it

You need [Ollama](https://ollama.com/download) and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
ollama pull qwen3:4b-instruct
uv venv -p 3.14 .venv
source .venv/bin/activate
uv pip install -r requirements.txt

python door_test.py --variant base --runs 1
python door_test.py --variant refresh --runs 1
python -m unittest discover tests
```

In `read`, `#` means it looked at the lock and `.` that it did not. In `truth`, `o` is right, `X` is wrong and `-` is
not graded.

To send the traces to Sentry, put `SENTRY_DSN=...` in a file named `.env` and add `--sentry`.

| File | What it does |
|---|---|
| `house.py` | starts Home Assistant with its demo devices, asks and checks |
| `door_test.py` | ten questions about the front door |
| `followup_test.py` | what each fix breaks |
| `wording_test.py` | other devices and other words |
| `devices_test.py` | five devices in one conversation |
| `unknown_test.py` | devices that the house does not have |
| `refresh_fix.py` | the fix |
| `history_fix.py` | the three earlier attempts |
| `grade.py` | reads what an answer claims |
| `sentry_tracing.py` | the spans sent to Sentry |
| `report.py` | the tables above |
| `record_demo.py` | records the answers of the [demo page](docs/) |

## Credits

I did not find this problem. It was reported in
[home-assistant/core#190437](https://github.com/home-assistant/core/issues/190437), with the OpenAI integration, and
[PR 199144](https://github.com/home-assistant/core/pull/199144) proposes a fix in the prompt. The `prompt` variant uses
the text of that PR.

Built on [Home Assistant](https://github.com/home-assistant/core), [Ollama](https://github.com/ollama/ollama),
[Qwen3](https://github.com/QwenLM/Qwen3) and the [Sentry SDK for Python](https://github.com/getsentry/sentry-python).

Also measured with [Ministral 3](https://ollama.com/library/ministral-3),
[Granite 4](https://ollama.com/library/granite4) and [Llama 3.1](https://ollama.com/library/llama3.1).

[MIT License](LICENSE)
