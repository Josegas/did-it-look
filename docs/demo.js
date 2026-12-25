// Plays back the answers saved by record_demo.py. A path is one letter per question:
// "LLU" means locked, locked, unlocked. The address keeps it, so #base-LLU can be shared.
const $ = (id) => document.getElementById(id);
const STATES = { L: "locked", U: "unlocked" };
const QUESTION = RECORDED.base.question;
const LONGEST = Math.max(...Object.keys(RECORDED.base.tree).map((p) => p.length));
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

let version = "base", path = "", door = "L", waiting = false;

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
  if (!turn.looked) strip.append(step("missing", "Reads the lock", "This step is missing"));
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

function item(letter, turn, question = QUESTION) {
  const li = make("li");
  li.append(make("p", "you", `You, with the door ${STATES[letter]}: ${question}`));
  if (turn) li.append(make("p", "answer", turn.answer), trace(turn), verdict(turn, letter));
  else li.append(make("p", "answer wait", "One moment"));
  return li;
}

function draw() {
  const tree = RECORDED[version].tree;
  const turns = [...path].map((letter, i) => [letter, tree[path.slice(0, i + 1)]]);
  $("log").replaceChildren(...turns.map(([letter, turn], i) => item(letter, waiting && i === turns.length - 1 ? null : turn)));
  $("log").scrollTop = $("log").scrollHeight;

  $("doorway").dataset.state = $("real").textContent = STATES[door];
  $("toggle").textContent = door === "L" ? "Unlock the door" : "Lock the door";
  $("toggle").disabled = waiting || path.length === LONGEST;
  $("ask").disabled = waiting;
  $("ask").hidden = path.length === LONGEST && !waiting;
  $("again").hidden = !path || waiting;
  document.querySelector(`input[value=${version}]`).checked = true;

  const done = waiting ? turns.slice(0, -1) : turns;
  // Like the installed version: the lamp keeps the color of the last answer, and it does not know if the door moved.
  $("house").dataset.lamp = !done.length ? "off" : done.at(-1)[1].looked ? "green" : "red";
  const looked = done.filter(([, t]) => t.looked).length, wrong = done.filter(([l, t]) => isWrong(t, l)).length;
  $("score").textContent = !done.length ? "" : `${done.length} asked, ${looked} looked, ${wrong} wrong.`
    + (done.length === LONGEST ? " The recording ends here." : "");
}

function remember() {
  history.replaceState(null, "", path ? `#${version}-${path}` : location.pathname);
}

$("toggle").onclick = () => { door = door === "L" ? "U" : "L"; draw(); };
$("again").onclick = () => { path = ""; door = "L"; remember(); draw(); $("ask").focus(); };
$("versions").onchange = (e) => { version = e.target.value; remember(); draw(); };
$("ask").onclick = () => {
  path += door;
  waiting = true;
  draw();
  setTimeout(() => {
    waiting = false;
    remember();
    draw();
    (path.length === LONGEST ? $("again") : $("ask")).focus({ preventScroll: true });
    if (innerWidth <= 832) document.querySelector("main").scrollIntoView({ behavior: calm ? "auto" : "smooth" });
  }, calm ? 0 : RECORDED[version].tree[path].ms);
};

const [, sharedVersion, sharedPath] = location.hash.match(/^#(\w+)-([LU]+)$/) ?? [];
if (RECORDED[sharedVersion]?.tree[sharedPath]) {
  version = sharedVersion;
  path = sharedPath;
  door = path.at(-1);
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
