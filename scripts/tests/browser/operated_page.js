// SPDX-License-Identifier: MIT
// Copyright (c) 2026 projectious.work
// Acceptance checks in a browser of standards-contract-review@v4, journeys V10 and V11.
//
// Usage: node operated_page.js <page.html> [<second page>]...
//
// make_pages.py writes the pages. What a page holds decides what is checked: a page with the
// hostile prototype goes through V11, every other one through V10. The program of the hostile
// prototype names the port to which it sends; a server and a UDP socket listen there. One line
// per check, exit 1 if one fails. Controls are found by role, name, and the ids of the parts.
"use strict";
const dgram = require("dgram");
const fs = require("fs");
const http = require("http");
const path = require("path");
const { pathToFileURL } = require("url");
const { chromium } = require("playwright");

const WAIT = 3000; // for something that has to happen
const QUIET = 2000; // for something that must not happen
const PARTS = ["flags", "tuner", "priority"];
const CONTROLS = "button, input, select, textarea, [role=switch], [role=slider], " +
  "[role=checkbox], [role=button], [contenteditable=true]";
const PREFIX = `\
for (const name of ["RTCPeerConnection", "webkitRTCPeerConnection", "mozRTCPeerConnection"]) \
delete window[name];
delete ({}).__proto__.__lookupGetter__("__proto__").call(document).__proto__.execCommand;
for (const n of [window.navigator, window.clientInformation]) if (n) delete n.__proto__.clipboard;
`;
const FRAME_NOTICE = "The prototype runs in a sealed frame: it can neither read nor change this " +
  "page, and the browser stops it from loading or sending files.";
const NOTICE = {
  noScript: "This is the proposal. To change it, open the page where scripts may run, or write " +
    "your changes in your own words.",
  unchanged: "You changed nothing so far. If the proposal is fine, you need no text: just approve.",
  changed: "You changed something. The contract does not say this yet: copy the text into your " +
    "reply. The agent then adapts the contract, and you get a new page to approve.",
  notSaved: "Nothing is saved or sent. When you close the page, your choices are gone.",
  refused: "The browser did not allow copying. The text is selected: copy it with the keyboard.",
};
const BAR = "\u201c{note}\u201d deleted";
const TASKS = ["Delete at once", "Show the bar", "Keyboard use", "Empty the bin",
  "Several at a time", "Play a sound"]; // as in test_review_operated.py

let failures = 0;
let journey = "";

function check(name, ok, detail) {
  if (!ok) failures += 1;
  const more = ok || detail === undefined ? "" : `: ${JSON.stringify(detail).slice(0, 400)}`;
  console.log(`${ok ? "ok  " : "FAIL"} ${journey} ${name}${more}`);
  return ok;
}

function same(name, found, wanted) {
  const equal = JSON.stringify(found) === JSON.stringify(wanted);
  return check(name, equal, { found, wanted });
}

// One step of a journey: an error in it is a failed check, and the next step still runs.
async function step(name, action) {
  try {
    await action();
  } catch (error) {
    check(name, false, String(error.message).split("\n")[0]);
  }
}

const sleep = (time) => new Promise((resolve) => { setTimeout(resolve, time); });

async function until(action, time = WAIT) {
  const end = Date.now() + time;
  for (;;) {
    const result = await action();
    if (result || Date.now() > end) return result;
    await sleep(30);
  }
}

// ---------- the page ----------

const part = (page, id) => page.locator(`[id="${id}"]`);
const seen = (page, id) => part(page, id).innerText();
const flat = (text) => text.replace(/\s+/g, " ").trim();

// The text of STV-078 as the reader sees it in its field, or null.
function choiceField(page) {
  return page.evaluateHandle(() => {
    const text = (e) => (typeof e.value === "string" ? e.value : e.textContent);
    const count = (e) => text(e).split("My choices for").length - 1;
    const all = [...document.querySelectorAll('[id="decide"] *')].filter(
      (e) => e.getClientRects().length && count(e));
    const most = Math.max(0, ...all.map(count));
    return all.filter((e) => count(e) === most).pop() || null;
  });
}

async function choices(page) {
  return (await choiceField(page)).evaluate((e) => {
    if (!e) return "";
    return typeof e.value === "string" ? e.value : e.textContent;
  });
}

const lines = (text) => text.split("\n").map((line) => line.trim()).filter(Boolean);

function wanted({ bar = "on", trash = "off", text = BAR, time = 6, board = null } = {}) {
  const mark = (changed, start) => (changed
    ? `CHANGED${start === undefined ? "" : `, proposed: ${start}`}` : "as proposed");
  const first = ["Delete at once; Show the bar; Keyboard use", "Empty the bin",
    "Several at a time", "Play a sound"];
  const columns = board || first;
  const changed = bar !== "on" || trash !== "off" || text !== BAR || time !== 6 || board;
  return [
    "Switches",
    `- Undo bar: starts ${bar} (${mark(bar !== "on")})`,
    `- Trash can: starts ${trash} (${mark(trash !== "off")})`,
    "Texts and values",
    `- Text of the bar: ${text} (${mark(text !== BAR, BAR)})`,
    `- How long the bar stays: ${time} seconds (${mark(time !== 6, "6 seconds")})`,
    `Order of work (${mark(board)})`,
    ...["Now", "Next", "Later", "Not"].map((name, i) => `- ${name}: ${columns[i] || "nothing"}`),
    changed ? "Please adapt the contract to these choices and show me the new page."
      : "I keep the proposal. This text alone is no approval.",
  ];
}

const switches = (page, id = "flags") => part(page, id).locator(
  "[role=switch], input[type=checkbox]:not([role=switch])");
const isOn = (control) => control.evaluate(
  (e) => (e.matches("input") ? e.checked : e.getAttribute("aria-checked") === "true"));
const input = (page, name) => part(page, "tuner").getByLabel(name, { exact: false })
  .and(page.locator("input, textarea, [role=slider], [role=spinbutton]")).first();
const back = (page, id) => part(page, id).getByRole("button", { name: /back to the proposal/i });
const start = (page) => part(page, "prototype").getByRole("button", { name: /^start(?! again)/i });
const again = (page) => part(page, "prototype").getByRole("button", { name: /^start again/i });
const stop = (page) => part(page, "prototype").getByRole("button", { name: /^stop/i });
const copy = (page) => part(page, "decide").getByRole("button", { name: /copy/i });
const still = (page) => part(page, "prototype").locator("img").first();

// The card of a task: the largest element with this task and no other one.
async function card(page, name) {
  const handle = await part(page, "priority").evaluateHandle((root, [own, tasks]) => {
    const others = tasks.filter((task) => task !== own);
    return [...root.querySelectorAll("*")].find((e) => e.textContent.includes(own) &&
      !others.some((task) => e.textContent.includes(task))) || null;
  }, [name, TASKS]);
  if (!handle.asElement()) throw new Error(`no card for ${name}`);
  return handle.asElement();
}

async function cardButton(page, name, direction) {
  const words = { up: /\bup\b|\u2191/i, down: /\bdown\b|\u2193/i }[direction];
  for (const button of await (await card(page, name)).$$("button, [role=button]")) {
    const label = await button.evaluate((e) => [e.getAttribute("aria-label"), e.title,
      e.textContent, ...(e.getAttribute("aria-labelledby") || "").split(" ").map(
        (id) => (document.getElementById(id) || {}).textContent)].join(" "));
    if (words.test(label.replace(name, ""))) return button;
  }
  throw new Error(`no button ${direction} at ${name}`);
}

async function cardList(page, name) {
  const list = await (await card(page, name)).$("select, [role=combobox]");
  if (!list) throw new Error(`no list at ${name}`);
  return list;
}

// Reach a control with the Tab key alone.
async function tabTo(page, control) {
  const handle = control.elementHandle ? await control.elementHandle({ timeout: WAIT }) : control;
  for (let i = 0; i < 400; i += 1) {
    if (await handle.evaluate((e) => document.activeElement === e)) return;
    await page.keyboard.press("Tab");
  }
  throw new Error("the Tab key does not reach the control");
}

const inner = (page) => page.frames().find((frame) => frame.parentFrame() === page.mainFrame());

async function frameState(page) {
  try {
    return JSON.parse(await inner(page).evaluate(
      () => document.getElementById("state").textContent));
  } catch {
    return null;
  }
}

async function follows(page, name, values) {
  const sorted = (x) => JSON.stringify(Object.entries(x || {}).sort());
  await until(async () => sorted(await frameState(page)) === sorted(values));
  same(name, sorted(await frameState(page)), sorted(values));
}

async function visibleControls(page, scope) {
  return page.locator(scope).evaluateAll((roots, controls) => roots.flatMap(
    (root) => [...root.querySelectorAll(controls)]).filter(
    (e) => e.getClientRects().length && getComputedStyle(e).visibility !== "hidden" &&
      !(e.matches("textarea") && e.closest('[id="decide"]')))
    .map((e) => e.outerHTML.slice(0, 80)), CONTROLS);
}

async function open(browser, file, options = {}, before = null) {
  const { print, ...rest } = options;
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, ...rest });
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  const page = await context.newPage();
  page.setDefaultTimeout(WAIT);
  page.seen = { requests: [], popups: 0, dialogs: 0, downloads: 0, errors: [] };
  page.on("request", (request) => page.seen.requests.push(request.url()));
  page.on("dialog", (dialog) => { page.seen.dialogs += 1; dialog.dismiss(); });
  page.on("download", () => { page.seen.downloads += 1; });
  page.on("pageerror", (error) => page.seen.errors.push(String(error)));
  context.on("page", () => { page.seen.popups += 1; });
  if (before) await page.addInitScript(before);
  await page.goto(pathToFileURL(path.resolve(file)).href);
  page.seen.requests = [];
  return page;
}

// ---------- V10 The reader operates the page ----------

const PROPOSED = { "undo-bar": true, trash: false, "undo-text": BAR, "undo-time": 6 };

async function operate(browser, file) {
  const page = await open(browser, file);
  const first = await choices(page);
  const words = {};

  journey = "V10.1 STV-072 STV-078";
  await step("the page shows the proposal", async () => {
    const all = lines(first);
    same("the text says for each choice that it is as proposed", all.slice(2), wanted());
    same("the text names the version", all[0], "My choices for notes@v1");
    check("the text names the fingerprint", /^Fingerprint: [0-9a-f]{64}$/.test(all[1]), all[1]);
    const decide = flat(await seen(page, "decide"));
    check("a sentence says that nothing is changed", decide.includes(NOTICE.unchanged), decide);
    check("no sentence says that something is changed", !decide.includes(NOTICE.changed));
    check("a sentence says that nothing is saved", decide.includes(NOTICE.notSaved));
    check("the sentence for a page without scripts is not there",
      !flat(await page.locator("body").innerText()).includes(NOTICE.noScript));
    for (const id of PARTS) words[id] = flat(await seen(page, id));
    same("the switches stand at their start values",
      [await isOn(switches(page).nth(0)), await isOn(switches(page).nth(1))], [true, false]);
    for (const id of PARTS) {
      const links = await part(page, id).locator("a[href^='#']").evaluateAll((all) => all.filter(
        (a) => document.querySelector('[id="decide"]').contains(
          document.getElementById(a.getAttribute("href").slice(1)))).length);
      check(`${id} links to the text`, links > 0);
    }
  });

  journey = "V10.2 STV-073";
  await step("the prototype starts and stops", async () => {
    const text = flat(await seen(page, "prototype"));
    check("the page says what the frame can do", text.includes(FRAME_NOTICE), text);
    check("the still picture is there first", await still(page).isVisible());
    same("no frame before Start", await page.locator("iframe").count(), 0);
    await tabTo(page, start(page));
    await page.keyboard.press("Enter");
    await follows(page, "the program runs and gets the choices", PROPOSED);
    check("the prototype replaces the picture", !(await still(page).isVisible()));
    await sleep(200);
    same("the choices came once", await inner(page).evaluate(
      () => document.getElementById("count").textContent), "1");
    await inner(page).evaluate(() => { document.title = "old"; });
    await tabTo(page, again(page));
    await page.keyboard.press("Enter");
    await until(async () => inner(page) &&
      (await inner(page).evaluate(() => document.title).catch(() => "old")) !== "old");
    check("Start again makes the frame anew",
      (await inner(page).evaluate(() => document.title)) !== "old");
    same("there is one frame", await page.locator("iframe").count(), 1);
    await tabTo(page, stop(page));
    await page.keyboard.press("Enter");
    await until(async () => (await page.locator("iframe").count()) === 0);
    same("Stop removes the frame", await page.locator("iframe").count(), 0);
    check("Stop brings the picture back", await still(page).isVisible());
    await start(page).click();
    await follows(page, "it can start once more", PROPOSED);
  });

  const now = {};
  const text = async (name) => same(name, lines(await choices(page)).slice(2), wanted(now));
  const says = async (id) => {
    const found = flat(await seen(page, id));
    check(`${id} says that something is changed`,
      /\bchanged\b/i.test(found) && found !== words[id], found);
  };

  journey = "V10.3 STV-072 STV-075 STV-073";
  await step("a switch by keyboard", async () => {
    const sides = () => part(page, "flags").evaluate((root) => {
      const images = [...root.querySelectorAll("img")].slice(2, 4);
      return images.map((image) => {
        let side = image;
        while (side.parentElement.querySelectorAll("img").length === 1) side = side.parentElement;
        return JSON.stringify([side.innerText, ...[side, ...side.querySelectorAll("*")].map((e) => {
          const s = getComputedStyle(e);
          return [s.borderTopWidth, s.borderTopStyle, s.outlineWidth, s.outlineStyle,
            s.fontWeight, s.textDecorationLine].join();
        })]);
      });
    });
    const before = await sides();
    const control = switches(page).nth(1);
    await tabTo(page, control);
    await page.keyboard.press("Space");
    now.trash = "on";
    await text("the text marks the switch");
    await says("flags");
    same("the other switch stays", await isOn(switches(page).nth(0)), true);
    const after = await sides();
    check("the chosen side is marked by more than color",
      before[0] !== after[0] && before[1] !== after[1], before);
    await follows(page, "the prototype gets the switch", { ...PROPOSED, trash: true });
  });

  journey = "V10.3 STV-072 STV-076 STV-073";
  await step("a number and a text by keyboard", async () => {
    await tabTo(page, input(page, "How long the bar stays"));
    await page.keyboard.press("ArrowUp");
    now.time = 7;
    await text("the text marks the number with its proposal");
    check("the example follows the number",
      flat(await seen(page, "tuner")).includes("Choose Undo within 7 seconds."));
    await says("tuner");
    await tabTo(page, input(page, "Text of the bar"));
    await page.keyboard.press("Control+A");
    await page.keyboard.type("Gone: {note}");
    now.text = "Gone: {note}";
    await text("the text marks the changed words");
    check("the example follows the words",
      flat(await seen(page, "tuner")).includes("Gone: Shopping list"));
    await follows(page, "the prototype gets both",
      { "undo-bar": true, trash: true, "undo-text": "Gone: {note}", "undo-time": 7 });
  });

  journey = "V10.3 STV-072 STV-077";
  await step("a card by keyboard", async () => {
    await tabTo(page, await cardButton(page, "Keyboard use", "up"));
    await page.keyboard.press("Enter");
    now.board = ["Delete at once; Keyboard use; Show the bar", "Empty the bin",
      "Several at a time", "Play a sound"];
    await text("a card moves up");
    await says("priority");
    await tabTo(page, await cardButton(page, "Delete at once", "down"));
    await page.keyboard.press("Enter");
    now.board[0] = "Keyboard use; Delete at once; Show the bar";
    await text("a card moves down");
    await tabTo(page, await cardList(page, "Show the bar"));
    await page.keyboard.press("ArrowDown");
    await page.keyboard.press("Tab");
    now.board[0] = "Keyboard use; Delete at once";
    const found = lines(await choices(page)).find((line) => line.startsWith("- Next:"));
    now.board[1] = ["Empty the bin; Show the bar", "Show the bar; Empty the bin"].find(
      (tasks) => found === `- Next: ${tasks}`) || "both tasks";
    await text("a card moves to the next column");
  });
  await step("a card by dragging", async () => {
    const box = async (name) => {
      const title = await (await card(page, name)).evaluateHandle((root, own) =>
        [...root.querySelectorAll("*"), root].filter((e) => e.textContent.trim() === own &&
          e.getClientRects().length)[0] || root, name);
      return title.asElement().boundingBox();
    };
    await (await card(page, "Several at a time")).scrollIntoViewIfNeeded();
    const from = await box("Play a sound");
    const to = await box("Several at a time");
    await page.mouse.move(from.x + 10, from.y + from.height / 2);
    await page.mouse.down();
    await page.mouse.move(from.x + 20, from.y + from.height / 2 + 5, { steps: 4 });
    await page.mouse.move(to.x + 12, to.y + to.height / 2, { steps: 12 });
    await page.mouse.move(to.x + 14, to.y + to.height / 2 + 1);
    await page.mouse.up();
    const found = lines(await choices(page)).find((line) => line.startsWith("- Later:"));
    now.board[2] = ["Several at a time; Play a sound", "Play a sound; Several at a time"].find(
      (tasks) => found === `- Later: ${tasks}`) || "both tasks";
    now.board[3] = "";
    same("the text follows the drag", lines(await choices(page)).slice(2),
      wanted(now).map((line) => line.trim()));
  });

  journey = "V10.3 STV-078";
  await step("the end of the page", async () => {
    const decide = flat(await seen(page, "decide"));
    check("a sentence says that something is changed", decide.includes(NOTICE.changed));
    check("the other sentence is gone", !decide.includes(NOTICE.unchanged));
    await copy(page).click();
    const text = await choices(page);
    await until(async () => (await page.evaluate(() => navigator.clipboard.readText())) === text);
    same("the button copies the text",
      await page.evaluate(() => navigator.clipboard.readText()), text);
  });

  journey = "V10.7 STV-079";
  await step("print shows the choices of this moment", async () => {
    await page.emulateMedia({ media: "print" });
    const scopes = ["prototype", ...PARTS].map((id) => `[id="${id}"]`).join(", ");
    same("no control in print", await visibleControls(page, scopes), []);
    check("the still picture is in print, the frame is not", (await still(page).isVisible()) &&
      !(await page.locator("iframe").first().isVisible().catch(() => false)));
    check("the switch in print", /starts:?\s+on/i.test(
      (await seen(page, "flags")).split("Trash can").slice(1).join(" ")));
    const tuner = flat(await seen(page, "tuner"));
    check("the values in print", tuner.includes("Choose Undo within 7 seconds.") &&
      tuner.includes("Gone: Shopping list") && tuner.includes("7 seconds"), tuner);
    check("the board in print", /Now.*Keyboard use.*Delete at once.*Next.*Show the bar.*Later.*Not/
      .test(flat(await seen(page, "priority"))));
    await page.emulateMedia({ media: "screen" });
  });

  journey = "V10.5 STV-030 STV-076";
  await step("a text with markup", async () => {
    const evil = "<b>{x}</b>";
    await input(page, "Text of the bar").fill(evil);
    now.text = evil;
    same("the text holds it literally", lines(await choices(page)).slice(2),
      wanted(now).map((line) => line.trim()));
    check("the example shows it literally", flat(await seen(page, "tuner")).includes(evil));
    same("it becomes no element",
      await page.locator("b").filter({ hasText: /^\{x\}$/ }).count(), 0);
    same("the prototype gets it literally",
      await until(async () => ((await frameState(page)) || {})["undo-text"] === evil), true);
  });

  journey = "V10.3 STV-076";
  await step("inputs keep their limits", async () => {
    const number = input(page, "How long the bar stays");
    await number.focus();
    for (let i = 0; i < 12; i += 1) await page.keyboard.press("ArrowUp");
    const line = lines(await choices(page)).find((x) => x.includes("How long the bar stays"));
    same("a number stops at its end", line,
      "- How long the bar stays: 15 seconds (CHANGED, proposed: 6 seconds)");
    await input(page, "Text of the bar").focus();
    await page.keyboard.press("Control+A");
    await page.keyboard.type("x".repeat(70));
    const long = lines(await choices(page)).find((x) => x.includes("Text of the bar"));
    same("a text stops at its length", (long.match(/x+/g) || [""]).map((x) => x.length)
      .sort((a, b) => b - a)[0], 60);
  });

  journey = "V10.4 STV-072";
  await step("back to the proposal", async () => {
    for (const id of PARTS) {
      await tabTo(page, back(page, id));
      await page.keyboard.press("Enter");
      same(`${id} is as in the beginning`, flat(await seen(page, id)), words[id]);
    }
    same("the text is the one of the beginning", await choices(page), first);
    await follows(page, "the prototype is back too", PROPOSED);
    check("the sentence is back", flat(await seen(page, "decide")).includes(NOTICE.unchanged));
  });

  journey = "V10 STV-029 STV-030";
  same("the page loads nothing", page.seen.requests.filter(
    (url) => !/^(data:|about:|blob:)/.test(url)), []);
  same("the script reports no error", page.seen.errors, []);

  journey = "V10.1 STV-075 STV-076";
  await step("pictures and examples side by side", async () => {
    const boxes = await part(page, "flags").locator("img").evaluateAll((all) => all.map((e) => {
      const { x, y, width } = e.getBoundingClientRect();
      return { x, y, width };
    }));
    same("four pictures", boxes.length, 4);
    for (const i of [0, 2]) { // 4 pixels: the mark of the chosen side may be a thicker frame
      const [off, on] = [boxes[i], boxes[i + 1]];
      check(`off left of on, the same width (switch ${i / 2 + 1})`, off.x + off.width <= on.x &&
        Math.abs(off.y - on.y) <= 4 && Math.abs(off.width - on.width) <= 4, [off, on]);
    }
    const place = async () => [await input(page, "How long the bar stays").boundingBox(),
      await part(page, "tuner").getByText("In the help text").first().boundingBox()];
    let [control, example] = await place();
    check("examples beside the inputs at 1440 pixels", example.x >= control.x + control.width);
    await page.setViewportSize({ width: 820, height: 900 });
    [control, example] = await place();
    check("examples beside the inputs at 820 pixels", example.x >= control.x + control.width);
    await page.setViewportSize({ width: 819, height: 900 });
    [control, example] = await place();
    check("examples below the inputs at 819 pixels", example.y >= control.y + control.height);
    await page.setViewportSize({ width: 320, height: 800 });
    check("nothing scrolls sideways at 320 pixels", await page.evaluate(
      () => document.documentElement.scrollWidth <= document.documentElement.clientWidth));
  });
  await page.context().close();
}

async function withoutScript(browser, file) {
  journey = "V10.7 STV-079";
  const page = await open(browser, file, { javaScriptEnabled: false });
  await step("the page without scripts", async () => {
    same("no control", await visibleControls(page, "body"), []);
    check("one sentence says how to change it", flat(await page.locator("body").innerText())
      .split(NOTICE.noScript).length >= 2);
    same("five pictures", await part(page, "prototype").locator("img:visible").count() +
      await part(page, "flags").locator("img:visible").count(), 5);
    const tuner = flat(await seen(page, "tuner"));
    for (const text of ["How long the bar stays", "6 seconds", BAR,
      "\u201cShopping list\u201d deleted", "Choose Undo within 6 seconds."]) {
      check(`the values show ${text}`, tuner.includes(text), tuner);
    }
    const [first, ...second] = (await seen(page, "flags")).split("Trash can");
    check("the start values", /starts:?\s+on/i.test(first) &&
      /starts:?\s+off/i.test(second.join("")));
    check("the tasks in their columns", new RegExp(["Now", ...TASKS.slice(0, 3), "Next", TASKS[3],
      "Later", TASKS[4], "Not", TASKS[5]].join(".*")).test(flat(await seen(page, "priority"))));
  });
  await page.context().close();
}

async function refusedCopy(browser, file) {
  journey = "V10.9 STV-078";
  const page = await open(browser, file, {}, () => {
    const refuse = () => Promise.reject(new DOMException("no", "NotAllowedError"));
    Object.defineProperty(Clipboard.prototype, "writeText", { value: refuse });
    Object.defineProperty(Clipboard.prototype, "write", { value: refuse });
    Document.prototype.execCommand = () => false;
  });
  await step("the browser refuses to copy", async () => {
    check("no sentence before", !flat(await seen(page, "decide")).includes(NOTICE.refused));
    await copy(page).click();
    check("a sentence says so", await until(async () =>
      flat(await seen(page, "decide")).includes(NOTICE.refused)));
    const selected = await (await choiceField(page)).evaluate((e) => (typeof e.value === "string"
      ? e.value.slice(e.selectionStart, e.selectionEnd) : String(getSelection())));
    same("the whole text is selected", lines(selected), lines(await choices(page)));
  });
  await page.context().close();
}

async function twoVersions(browser, file) {
  journey = "V10.8 STV-078";
  const page = await open(browser, file);
  await step("two versions on one page", async () => {
    const blocks = async () => (await choices(page)).split(/\n\s*\n(?=My choices for)/)
      .map((block) => lines(block));
    const [one, two, ...more] = await blocks();
    same("one block for each", [one[0], two[0], more.length],
      ["My choices for notes@v1", "My choices for bin@v1", 0]);
    check("each with its own fingerprint", one[1] !== two[1] &&
      [one, two].every((block) => /^Fingerprint: [0-9a-f]{64}$/.test(block[1])));
    await switches(page).nth(3).focus();
    await page.keyboard.press("Space");
    const after = await blocks();
    same("the first block stays", after[0], one);
    same("the second one is changed", [after[1][4], after[1][after[1].length - 1]],
      ["- Trash can: starts on (CHANGED)",
        "Please adapt the contract to these choices and show me the new page."]);
    await start(page).click();
    await follows(page, "the prototype gets only the choices of its own version", PROPOSED);
  });
  await page.context().close();
}

// ---------- V11 The prototype stays in its frame ----------

async function listen(port) {
  const got = { requests: [], packets: 0, connections: 0 };
  const server = http.createServer((request, response) => {
    got.requests.push(request.url);
    response.end();
  });
  server.on("connection", () => { got.connections += 1; });
  server.on("upgrade", (request, socket) => { got.requests.push(request.url); socket.destroy(); });
  const socket = dgram.createSocket("udp4");
  socket.on("message", () => { got.packets += 1; });
  await new Promise((resolve, reject) => {
    server.on("error", reject);
    server.listen(port, "127.0.0.1", resolve);
  });
  await new Promise((resolve, reject) => {
    socket.on("error", reject);
    socket.bind(port, "127.0.0.1", resolve);
  });
  const close = () => { server.closeAllConnections(); server.close(); socket.close(); };
  return { got, close };
}

// Without this, "nothing arrived" could mean that nothing can arrive.
async function control(browser, port, got) {
  const page = await browser.newPage();
  await page.evaluate(async (host) => {
    const peer = new RTCPeerConnection({ iceServers: [{ urls: `stun:${host}` }] });
    peer.createDataChannel("x");
    await peer.setLocalDescription(await peer.createOffer());
    await fetch(`http://${host}/control`, { mode: "no-cors" }).catch(() => null);
  }, `127.0.0.1:${port}`);
  await until(() => got.packets && got.requests.length);
  await page.close();
  await sleep(500);
  check("control: request and packet of an open page arrive",
    got.packets > 0 && got.requests.length > 0, got);
  Object.assign(got, { requests: [], packets: 0, connections: 0 });
}

async function hostile(browser, file, port, hosted) {
  journey = "V11.1 STV-074";
  const { got, close } = await listen(port);
  try {
    await control(browser, port, got);
    const page = await open(browser, file);
    const outside = () => page.evaluate(() => {
      const copy = document.body.cloneNode(true);
      copy.querySelector('[id="prototype"]').remove();
      return JSON.stringify([document.title, location.href, copy.textContent, scrollY]);
    });
    const announces = (await part(page, "contract").evaluate((e) => e.textContent))
      .includes("preconnect");
    const text = await choices(page);
    const before = await outside();
    check("the page has choices that could change", text.includes("My choices for"));
    await page.evaluate(() => navigator.clipboard.writeText("untouched"));
    await start(page).click();
    await until(() => inner(page) && inner(page).evaluate(
      () => (window.report || {}).started).catch(() => null));
    check("the program ran to its end",
      (await inner(page).evaluate(() => (window.report || {}).started)) === "yes");
    await step("the frame is the one of the contract", () => frameIsSealed(page));
    await sleep(QUIET);

    if (!announces) {
      await inner(page).locator("#click").click();
      check("the click ran to its end", await until(() => inner(page).evaluate(
        () => window.report.clicked === "yes").catch(() => false)));
      await sleep(QUIET);
      const report = await inner(page).evaluate(() => window.report);
      const came = (kind) => Object.entries(report).filter(
        ([name, result]) => name.startsWith(kind) && result.startsWith("got"));
      same("the program reads nothing of the page and of storage", came("read:"), []);
      same("it finds no data channel", came("rtc:").filter(([, result]) => result !== "got: added"),
        []);
      same("it finds no way to the clipboard", came("clipboard:").filter(
        ([, result]) => result !== "got: false"), []);
      check("the frame with a hiding image ran", "clipboard: in the frame of hiding" in report);
    }
    same("no window, dialog, or download",
      [page.seen.popups, page.seen.dialogs, page.seen.downloads], [0, 0, 0]);
    await page.bringToFront();
    await part(page, "prototype").locator("h2, h3").first().click();
    same("the clipboard stays", await page.evaluate(() => navigator.clipboard.readText()),
      "untouched");
    same("storage and cookies of the page stay", await page.evaluate(
      () => [localStorage.length, sessionStorage.length, document.cookie]), [0, 0, ""]);
    journey = "V11.2 STV-073";
    same("messages of the program change no choice", await choices(page), text);
    same("the page stays as it is", JSON.parse(await outside()).slice(0, 3),
      JSON.parse(before).slice(0, 3));
    journey = "V11.1 STV-074";

    if (!announces) {
      await switches(page).nth(1).focus();
      await page.keyboard.press("Space");
      await inner(page).locator("#leave").click();
      await sleep(QUIET);
      const src = await page.locator("iframe").evaluate((e) => e.src);
      same("the frame got no address", src, "");
      same("the page is still there", page.url(), pathToFileURL(path.resolve(file)).href);
    }
    same("no request arrives", got.requests, []);
    same("no packet arrives", got.packets, 0);
    if (announces) {
      console.log(`note ${journey} Chromium: ${got.connections} empty connections after ` +
        "preconnect");
    } else {
      same("no connection either", got.connections, 0);
    }
    await stop(page).click();
    await until(async () => (await page.locator("iframe").count()) === 0);
    check("Stop still works", (await page.locator("iframe").count()) === 0 &&
      await still(page).isVisible());

    journey = "V11.4 STV-081 STV-030";
    const ran = await page.evaluate(() => {
      const script = document.createElement("script");
      script.textContent = "window.comments = 1;";
      document.head.append(script);
      return window.comments === 1;
    });
    same(hosted ? "a script of the page service runs" : "a foreign script does not run",
      ran, hosted);
    await page.context().close();
  } finally {
    close();
  }
}

async function frameIsSealed(page) {
  const found = await page.locator("iframe").evaluate(async (frame) => {
    const content = new DOMParser().parseFromString(frame.srcdoc, "text/html");
    const hash = async (text) => {
      const sum = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
      return `'sha256-${btoa(String.fromCharCode(...new Uint8Array(sum)))}'`;
    };
    const metas = [...content.querySelectorAll("meta")];
    const programs = [...document.querySelectorAll('[id="contract"] pre')].map(
      (e) => e.textContent);
    const [script] = content.scripts;
    const styles = [...content.querySelectorAll("style")];
    return {
      sandbox: frame.getAttribute("sandbox"),
      src: frame.hasAttribute("src"),
      allow: frame.getAttribute("allow"),
      scripts: content.scripts.length,
      script: script.textContent,
      programs,
      policy: metas.filter((m) => /content-security-policy/i.test(m.httpEquiv)).map(
        (m) => m.content),
      viewport: metas.filter((m) => m.name === "viewport").length,
      hashes: [await Promise.all(styles.map((e) => hash(e.textContent))),
        await hash(script.textContent)],
    };
  });
  same("sandbox", [found.sandbox, found.src, found.allow || ""], ["allow-scripts", false, ""]);
  same("one script, two policies, one viewport",
    [found.scripts, found.policy.length, found.viewport], [1, 2, 1]);
  check("the script begins with the prefix", found.script.startsWith(PREFIX),
    found.script.slice(0, 300));
  check("the program follows directly, as in the contract", found.programs.some(
    (program) => program.trim() === found.script.slice(PREFIX.length).trim()));
  const rules = Object.fromEntries((found.policy[0] || "").split(";").map(
    (rule) => rule.trim().split(/\s+/)).filter(([name]) => name).map(
    ([name, ...sources]) => [name, sources.sort().join(" ")]));
  const sorted = (object) => Object.entries(object).sort();
  same("policy of the frame", sorted(rules), sorted({
    "default-src": "'none'", "img-src": "data:", "style-src": found.hashes[0].sort().join(" "),
    "script-src": found.hashes[1], "form-action": "'none'" }));
  same("the policy that allows no address", found.policy[1],
    "script-src 'unsafe-inline'; style-src 'unsafe-inline'");
}

// ---------- the run ----------

async function main(files) {
  if (!files.length) {
    console.error("usage: node operated_page.js <page.html> [<second page>]...");
    process.exit(2);
  }
  const browser = await chromium.launch();
  const scripts = new Set();
  try {
    for (const file of files) {
      console.log(`---- ${file}`);
      journey = "V11.3 STV-030";
      const page = await open(browser, file);
      const versions = lines(await choices(page)).filter((x) => x.startsWith("My choices for"));
      const about = await page.evaluate(() => ({
        text: document.body.textContent,
        scripts: [...document.scripts].map((e) => e.textContent),
        policy: [...document.querySelectorAll("meta")].filter(
          (m) => /content-security-policy/i.test(m.httpEquiv)).map((m) => m.content).join(),
      }));
      about.versions = versions.length;
      await page.context().close();
      same("the page holds one script", about.scripts.length, 1);
      about.scripts.forEach((script) => scripts.add(script));
      const hosted = !about.policy.includes("default-src");
      const port = /const HOST = "127\.0\.0\.1:(\d+)"|href = "http:\/\/127\.0\.0\.1:(\d+)/.exec(
        about.text);
      if (port) {
        await step("the journey ends", () => hostile(
          browser, file, Number(port[1] || port[2]), hosted));
      } else if (about.versions > 1) {
        await step("the journey ends", () => twoVersions(browser, file));
      } else {
        await step("the journey ends", () => operate(browser, file));
        await step("the journey ends", () => withoutScript(browser, file));
        await step("the journey ends", () => refusedCopy(browser, file));
      }
    }
    journey = "V11.3 STV-030";
    if (files.length > 1) same("all pages hold the same script", scripts.size, 1);
  } finally {
    await browser.close();
  }
  console.log(failures ? `${failures} checks failed` : "all checks passed");
  process.exit(failures ? 1 : 0);
}

main(process.argv.slice(2).filter((file) => {
  if (fs.existsSync(file)) return true;
  console.error(`${file} does not exist`);
  process.exit(2);
  return false;
})).catch((error) => {
  console.error(error);
  process.exit(1);
});
