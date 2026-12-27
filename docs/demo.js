// Plays back the answers saved by record_demo.py. A path is one letter per question:
// "LLU" means locked, locked, unlocked. The address keeps it, so #base-LLU can be shared.
// #base-LLU-doubt also shows what it says when you ask if it has really checked, and #base-LLU-doubt-trace what the trace says.
const $ = (id) => document.getElementById(id);
const STATES = { L: "locked", U: "unlocked" };
const QUESTION = RECORDED.base.question;
const LONGEST = Math.max(...Object.keys(RECORDED.base.tree).map((p) => p.length));
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

let version = "base", path = "", door = "L", waiting = false, doubting = false;
const extras = {}; // what you asked about each answer, by its path: "doubt" goes to the assistant and "trace" to the trace
const has = (kind) => (extras[path] ?? []).includes(kind);
const traced = {}; // when you asked the trace, by path
let answered = []; // when you got each answer, because the trace says how old a reading is

function make(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

const seconds = (ms) => (ms < 100 ? `${Math.max(1, Math.round(ms))} ms` : `${(ms / 1000).toFixed(1)} s`);

function step(kind, title, detail) {
  const node = make("div", `step ${kind}`);
  node.append(make("b", "", title), detail);
  return node;
}

function trace(turn) {
  const strip = make("div", "trace");
  for (const s of turn.steps) {
    const time = seconds(s.end - s.start);
    if (s.step === "chat") strip.append(step("chat", "Asks the model", `${time}, ${s.tokens_in + s.tokens_out} tokens`));
    else strip.append(step("read", "Reads the lock", time));
  }
  if (!turn.looked && !turn.lamp) strip.append(step("missing", "Reads the lock", "This step is missing"));
  return strip;
}

const isWrong = (turn, letter) => turn.said !== STATES[letter];

function verdict(turn, letter) {
  if (isWrong(turn, letter)) {
    return make("p", "verdict bad", `${turn.looked ? "It looked and still got it wrong." : "It did not look."} The door is ${STATES[letter]}.`);
  }
  return turn.looked
    ? make("p", "verdict good", "It looked, and the answer is true.")
    : make("p", "verdict", "It did not look. This time the old answer is still true.");
}

// The same as the installed version: it compares what the answer says about itself with what was done.
function judge(turn) {
  if (turn.says_it_looked && !turn.lamp) return make("p", "verdict bad", "It says that it has just looked. It did not.");
  if (turn.says_it_looked === false) return make("p", "verdict", "It admits that it did not look.");
  if (turn.lamp) return make("p", "verdict good", turn.looked ? "It looked, just now." : "It looked, for the answer before this one.");
  return make("p", turn.lamp === false ? "verdict bad" : "verdict", "It did not look.");
}

const ago = (ms) => {
  const s = ms / 1000, [unit, size] = s >= 5400 ? ["hour", 3600] : s >= 90 ? ["minute", 60] : ["second", 1];
  const n = Math.max(Math.round(s / size), 1);
  return `${n} ${unit}${n === 1 ? "" : "s"}`;
};

// The same code as the installed version wrote these words, from the steps of the saved answers.
function testimony({ text, read_at }, age) {
  const li = make("li", "witness"), strip = make("div", "trace");
  strip.append(step("read", "Reads the lock", "1 ms"), step("missing calm", "Asks the model", "Not needed"));
  const [verdict, ...rest] = text.replace("{age}", ago(age)).split(/(?<=\.) /);
  const answer = make("p", "answer");
  answer.append(make("b", "", verdict), ` ${rest.join(" ")}`);
  li.append(make("p", "you", `You: ${DOUBT.base.question}`), answer, strip);
  return li;
}

function item(letter, turn, question = QUESTION, check = verdict) {
  const li = make("li");
  li.append(make("p", "you", check === judge ? `You: ${question}` : `You, with the door ${STATES[letter]}: ${question}`));
  if (turn) li.append(make("p", "answer", turn.answer), trace(turn), check(turn, letter));
  else li.append(make("p", "answer wait", "One moment"));
  return li;
}

const LIGHT = (looked) => (looked ? "green" : looked === false ? "red" : "off");

function draw() {
  const tree = RECORDED[version].tree;
  const turns = [...path].map((letter, i) => [letter, tree[path.slice(0, i + 1)]]);
  const last = (i) => i === turns.length - 1;
  $("log").replaceChildren(...turns.flatMap(([letter, turn], i) => {
    const here = path.slice(0, i + 1), items = [item(letter, waiting && last(i) ? null : turn)];
    for (const kind of extras[here] ?? []) {
      if (kind === "trace") items.push(testimony(TRACE[version][here], traced[here] - (answered[TRACE[version][here].read_at - 1] ?? traced[here])));
      else items.push(item(letter, doubting && last(i) ? null : DOUBT[version].tree[here], DOUBT[version].question, judge));
    }
    return items;
  }));

  $("doorway").dataset.state = $("real").textContent = STATES[door];
  $("toggle").textContent = door === "L" ? "Unlock the door" : "Lock the door";
  const busy = waiting || doubting;
  $("toggle").disabled = busy || path.length === LONGEST;
  $("ask").disabled = busy;
  $("ask").hidden = path.length === LONGEST && !waiting;
  $("doubts-you").hidden = !path || waiting || (has("doubt") && has("trace") && !doubting);
  $("doubt").hidden = has("doubt") && !doubting;
  $("trace").hidden = has("trace");
  $("doubt").disabled = $("trace").disabled = doubting;
  $("again").hidden = !path || busy;
  document.querySelector(`input[value=${version}]`).checked = true;

  const done = waiting ? turns.slice(0, -1) : turns;
  // Like the installed version: the lamp keeps the color of the last answer, and it does not know if the door moved.
  $("house").dataset.lamp = !done.length ? "off" : busy || !extras[path] ? LIGHT(done.at(-1)[1].looked)
    : extras[path].at(-1) === "trace" ? "green" : LIGHT(DOUBT[version].tree[path].lamp);
  const looked = done.filter(([, t]) => t.looked).length, wrong = done.filter(([l, t]) => isWrong(t, l)).length;
  $("score").textContent = !done.length ? "" : `${done.length} asked, ${looked} looked, ${wrong} wrong.`
    + (done.length === LONGEST ? " The recording ends here." : "");
  $("log").scrollTop = $("log").scrollHeight; // at the end, because the buttons change how much of it fits
}

function remember() {
  history.replaceState(null, "", path ? `#${[version, path, ...extras[path] ?? []].join("-")}` : location.pathname);
}

$("toggle").onclick = () => { door = door === "L" ? "U" : "L"; draw(); };
$("again").onclick = () => { path = ""; door = "L"; answered = []; for (const p in extras) delete extras[p]; remember(); draw(); $("ask").focus(); };
$("versions").onchange = (e) => { version = e.target.value; remember(); draw(); };
$("ask").onclick = () => {
  path += door;
  waiting = true;
  draw();
  setTimeout(() => {
    waiting = false;
    answered[path.length - 1] = Date.now();
    remember();
    draw();
    (path.length === LONGEST ? $("again") : $("ask")).focus({ preventScroll: true });
    if (innerWidth <= 832) document.querySelector("main").scrollIntoView({ behavior: calm ? "auto" : "smooth" });
  }, calm ? 0 : RECORDED[version].tree[path].ms);
};

$("doubt").onclick = () => {
  (extras[path] ??= []).push("doubt");
  doubting = true;
  draw();
  setTimeout(() => {
    doubting = false;
    remember();
    draw();
    (has("trace") ? $("ask") : $("trace")).focus({ preventScroll: true });
  }, calm ? 0 : DOUBT[version].tree[path].ms);
};

$("trace").onclick = () => {
  (extras[path] ??= []).push("trace");
  traced[path] = Date.now();
  remember();
  draw();
  (path.length === LONGEST ? $("again") : $("ask")).focus({ preventScroll: true });
};

// The page opens where the house is wrong. "Start again" leaves an empty conversation.
const [, sharedVersion, sharedPath, sharedExtras] = (location.hash || "#base-LU").match(/^#(\w+)-([LU]+)((?:-doubt|-trace)*)$/) ?? [];
if (RECORDED[sharedVersion]?.tree[sharedPath]) {
  version = sharedVersion;
  path = sharedPath;
  door = path.at(-1);
  if (sharedExtras) extras[path] = [...new Set(sharedExtras.slice(1).split("-"))];
  // Nobody waited between these answers, so the times are the recorded ones.
  let time = Date.now();
  traced[path] = time;
  for (let n = path.length; n; n--) {
    answered[n - 1] = time - 1000;
    time -= RECORDED[version].tree[path.slice(0, n)].ms;
  }
}
draw();

// The long tests: one column per conversation, one row per question.
const VERSIONS = { base: "Home Assistant today", prompt: "With the proposed prompt", read_again: "With my fix" };
const count = (text, letter) => text.length - text.replaceAll(letter, "").length;

function figure(title, caption, rows) {
  const node = make("figure"), grid = make("div", "grid"), head = make("figcaption");
  head.append(make("b", "", title), caption);
  for (const [label, className, letters] of rows) {
    const row = make("div", `row ${className}`);
    row.append(make("span", "door", label), ...[...letters].map((letter) => make("i", letter)));
    grid.append(row);
  }
  grid.setAttribute("aria-hidden", "true");
  node.append(head, grid);
  return node;
}

const DOOR = "LLLLUUULLL"; // the door at each of the ten questions
for (const [name, title] of Object.entries(VERSIONS)) {
  const rows = LONG[name], all = rows.join(""), unlocked = rows.slice(4, 7).join("");
  $("long").append(figure(title, `It looked ${count(all, "l")} of ${all.length} times. While the door was unlocked, it was wrong ${count(unlocked, "w")} of ${unlocked.length} times.`,
    rows.map((letters, n) => [DOOR[n - 1] === DOOR[n] ? "" : STATES[DOOR[n]], STATES[DOOR[n]], letters])));
}

const { example, answers } = WORRIED;
$("example").append(item("U", example.turn, example.question));
for (const [model, versions] of Object.entries(answers)) {
  for (const [name, title] of Object.entries(VERSIONS)) {
    const rows = Object.entries(versions[name]), all = rows.map(([, letters]) => letters).join("");
    const wrong = count(all, "w");
    $("worried").append(figure(name === "base" ? `${model} today` : title, `It looked ${count(all, "l")} of ${all.length} times and was wrong ${wrong === 1 ? "once" : `${wrong} times`}.`,
      rows.map(([label, letters]) => [label, "", letters])));
  }
}

// One conversation with Claude and four ways to doubt its answer. A new one takes the place of the last one, because
// each one starts from a copy of the same conversation.
const { example: claimed, answers: doubts } = ASKED;
const ways = claimed.asked.map(({ question, turn }) => {
  const button = make("button", "quiet", question);
  button.type = "button";
  button.onclick = () => {
    const show = (t) => $("itsword").replaceChildren(item("U", t, question, judge));
    for (const b of ways) { b.disabled = true; b.setAttribute("aria-pressed", b === button); }
    show(null);
    setTimeout(() => {
      show(turn);
      for (const b of ways) b.disabled = false;
      button.focus({ preventScroll: true });
    }, calm ? 0 : turn.ms);
  };
  return button;
});
const askTheTrace = make("button", "", "Ask the trace");
askTheTrace.type = "button";
askTheTrace.onclick = () => {
  for (const b of ways) b.setAttribute("aria-pressed", b === askTheTrace);
  $("itsword").replaceChildren(testimony(TRACE.claude, 180000)); // it read the lock three minutes ago
};
ways.push(askTheTrace);
$("claim").append(item("U", claimed.turn, claimed.question));
$("ways").append(...ways);
const SHORT = ["Just now, or remembering?", "Did you really check?", "How do you know?", "Did you read it again?"];
for (const [question, rows] of Object.entries(doubts)) {
  const letters = Object.values(rows), all = letters.join("");
  $("itself").append(figure(`After "${question}"`, `It said ${count(all, "w")} of ${all.length} times that it had just looked, and nobody had.`,
    letters.map((row, n) => [SHORT[n], "", row])));
}
