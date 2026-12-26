# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The script and the style sheet of pages with a part that the reader operates."""

SCRIPT = r"""
"use strict";
// The one script of the page. It is part of the tool, takes everything it needs from the
// elements of the page, and writes text only. It sends nothing and listens to no message.
{
const all = (sel, from = document) => [...from.querySelectorAll(sel)];
const one = (sel, from = document) => from.querySelector(sel);
const box = one("#choices"), out = one("#choice-text");
document.documentElement.classList.remove("js-off");
const isOn = t => t.getAttribute("aria-checked") === "true";
const proposed = t => t.dataset.start === "on";
const put = (text, words) => text.replace(/\{([\w-]+)\}/g, (all, key) =>
  Object.hasOwn(words, key) ? words[key] : all);
// A number as the contract writes it: a browser may use an exponent for a small one.
const plain = n => /e/i.test(n) ? Number(n).toFixed(20).replace(/\.?0+$/, "") : n;
// A screen reader reads a status each time it is written, so only a new text is.
const say = (el, text) => { if (el.textContent !== text) el.textContent = text; };
const word = same => same ? "as proposed" : "CHANGED";

// What belongs to one version: its switches, inputs, cards, and frame.
function scope(id) {
  const parts = all(`.op[data-version="${id}"]`), find = sel => parts.flatMap(p => all(sel, p));
  const switches = find(".toggle"), inputs = find("[data-value]"), cards = find(".card");
  const columns = find(".col"), head = one(`[data-head="${id}"]`), said = find(".said")[0];
  const shown = i => i.type === "range" && Number(i.value) === Number(i.dataset.start) ?
    i.dataset.start : i.type === "range" ? plain(i.value) : i.value;
  const cardsOf = col => all(".card", col);
  const order = () => JSON.stringify(columns.map(col => cardsOf(col).map(c => c.dataset.task)));
  const startOrder = order();
  let frame = null, held = null;

  const values = () => Object.fromEntries([
    ...inputs.map(i => [i.dataset.value, i.type === "range" ? Number(i.value) : i.value]),
    ...switches.map(t => [t.dataset.key, isOn(t)])]);
  const changed = {
    flags: () => switches.filter(t => isOn(t) !== proposed(t)).length,
    tuner: () => inputs.filter(i => shown(i) !== i.dataset.start).length,
    priority: () => order() !== startOrder ? 1 : 0,
  };
  const count = () => changed.flags() + changed.tuner() + changed.priority();

  function text() {
    const lines = [`My choices for ${head.dataset.ref}`, `Fingerprint: ${head.dataset.fingerprint}`, ""];
    if (switches.length) {
      lines.push("Switches");
      for (const t of switches)
        lines.push(`- ${t.dataset.name}: starts ${isOn(t) ? "on" : "off"} (${word(isOn(t) === proposed(t))})`);
      lines.push("");
    }
    if (inputs.length) {
      lines.push("Texts and values");
      for (const i of inputs) {
        const same = shown(i) === i.dataset.start, unit = i.dataset.unit ? " " + i.dataset.unit : "";
        lines.push(`- ${i.dataset.name}: ${shown(i)}${unit} (${word(same)}${same ? "" : `, proposed: ${i.dataset.start}${unit}`})`);
      }
      lines.push("");
    }
    if (cards.length) {
      lines.push(`Order of work (${word(!changed.priority())})`);
      for (const col of columns)
        lines.push(`- ${col.dataset.column}: ${cardsOf(col).map(c => c.dataset.name).join("; ") || "nothing"}`);
      lines.push("");
    }
    lines.push(count() ? "Please adapt the contract to these choices and show me the new page."
                       : "I keep the proposal. This text alone is no approval.");
    return lines.join("\n");
  }

  function draw() {
    const texts = Object.fromEntries(inputs.map(i => [i.dataset.value, shown(i)]));
    for (const t of switches) {
      const card = t.closest(".switch"), words = isOn(t) ? "Starts on" : "Starts off";
      one("span", t).textContent = one(".now", card).textContent = words;
      for (const s of all(".side", card)) s.classList.toggle("is", (s.dataset.side === "on") === isOn(t));
    }
    for (const i of inputs) {
      const words = `${shown(i)}${i.dataset.unit ? " " + i.dataset.unit : ""}`;
      one("output", i.closest(".field")).textContent = words;
      if (i.type === "range") i.setAttribute("aria-valuetext", words);
    }
    for (const s of find("[data-sample]"))
      s.textContent = put(put(s.dataset.sample, texts), JSON.parse(s.dataset.fill));
    for (const col of columns) cardsOf(col).forEach((c, at, list) => {
      one("select", c).value = col.dataset.column;
      one("[data-go='-1']", c).disabled = at === 0;
      one("[data-go='1']", c).disabled = at === list.length - 1;
      c.classList.toggle("moved", col.dataset.column !== c.dataset.start);
    });
    for (const part in changed) {
      const n = changed[part]();
      for (const el of find(`[data-count="${part}"]`))
        say(el, !n ? "As proposed" : part === "priority" ? "Changed" : `${n} changed`);
      for (const b of find(`[data-reset="${part}"]`)) b.disabled = !n;
    }
    frame?.contentWindow?.postMessage(values(), "*");
    write();
  }

  for (const t of switches) t.addEventListener("click", () => { t.setAttribute("aria-checked", !isOn(t)); draw(); });
  for (const i of inputs) i.addEventListener("input", draw);

  function tell(card) {
    const col = card.closest(".col"), list = cardsOf(col);
    said.textContent = `${card.dataset.name}: ${col.dataset.column}, place ${list.indexOf(card) + 1} of ${list.length}`;
  }
  for (const c of cards) {
    c.draggable = true;
    one("select", c).addEventListener("change", e => {
      one("ol", columns.find(col => col.dataset.column === e.target.value)).append(c);
      draw(); tell(c); e.target.focus();
    });
    for (const b of all("[data-go]", c)) b.addEventListener("click", () => {
      if (b.dataset.go < 0) c.previousElementSibling?.before(c); else c.nextElementSibling?.after(c);
      draw(); tell(c); (b.disabled ? one("[data-go]:not([disabled])", c) : b)?.focus();
    });
    c.addEventListener("dragstart", e => { held = c; e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", c.dataset.name); });
    c.addEventListener("dragend", () => { held = null; for (const col of columns) col.classList.remove("over"); });
  }
  for (const col of columns) {
    col.addEventListener("dragover", e => { if (held) { e.preventDefault(); col.classList.add("over"); } });
    col.addEventListener("dragleave", e => { if (!col.contains(e.relatedTarget)) col.classList.remove("over"); });
    col.addEventListener("drop", e => {
      if (!held) return;
      e.preventDefault();
      const c = held, next = cardsOf(col).find(o => o !== c && e.clientY < o.getBoundingClientRect().top + o.offsetHeight / 2);
      if (next) next.before(c); else one("ol", col).append(c);
      draw(); tell(c);
    });
  }

  const resets = {
    flags() { for (const t of switches) t.setAttribute("aria-checked", proposed(t)); },
    tuner() { for (const i of inputs) i.value = i.dataset.start; },
    priority() {
      JSON.parse(startOrder).forEach((ids, n) =>
        one("ol", columns[n]).append(...ids.map(task => cards.find(c => c.dataset.task === task))));
      said.textContent = "";
    },
  };
  for (const b of find("[data-reset]")) b.addEventListener("click", () => {
    resets[b.dataset.reset](); draw(); b.nextElementSibling.focus();
  });

  for (const stage of find("[data-frame]")) {
    const start = one("[data-start-frame]", stage), stop = one("[data-stop-frame]", stage), still = one("img, .still", stage);
    const end = () => { frame?.remove(); frame = null; still.hidden = false; start.textContent = "Start"; stop.disabled = true; };
    start.addEventListener("click", () => {
      end();
      const f = document.createElement("iframe");
      f.setAttribute("sandbox", "allow-scripts");
      f.title = stage.dataset.title;
      f.height = stage.dataset.height;
      f.srcdoc = stage.dataset.frame;
      f.addEventListener("load", () => { if (frame === f) f.contentWindow.postMessage(values(), "*"); });
      frame = f; still.hidden = true; still.after(f);
      start.textContent = "Start again"; stop.disabled = false;
    });
    stop.addEventListener("click", () => { end(); start.focus(); });
  }
  return { head, text, count, draw };
}

const scopes = [...new Set(all(".op").map(p => p.dataset.version))].map(scope);
function write() {
  if (!out) return;
  const told = scopes.filter(s => s.head);
  out.value = told.map(s => s.text()).join("\n\n");
  say(one("#choice-state"), told.some(s => s.count()) ? box.dataset.changed : box.dataset.unchanged);
  one("#copied").textContent = "";
}
one("#copy")?.addEventListener("click", async () => {
  const note = one("#copied");
  try { await navigator.clipboard.writeText(out.value); note.textContent = "Copied"; }
  catch { out.focus(); out.select(); note.textContent = box.dataset.refused; }
});
for (const s of scopes) s.draw();
}
"""

OPERATED_STYLE = """
.js-off [data-js]{display:none!important}
html:not(.js-off) .no-js{display:none}
.op{margin-bottom:22px}
.op button,.op select,.op input,.choice button{font:inherit;font-size:16px;min-height:44px;border-radius:min(var(--radius),8px);border:1px solid var(--soft);background:var(--surface);color:var(--ink);padding:0 14px}
.op button,.choice button{cursor:pointer;font-weight:600}
.op button.main,.choice button{background:var(--heading);color:var(--ground);border-color:var(--heading)}
.op button[disabled]{opacity:.45;cursor:default}
.state{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin:16px 0 0;font-size:15px;color:var(--soft)}
.state b{color:var(--heading)}.js-off .state{display:none}
.stage{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden}
.stage iframe{display:block;width:100%;border:0;background:#fff}
.stage img{display:block;max-width:100%;height:auto;margin:auto}.stage img[hidden]{display:none}
.stage .top{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;padding:12px 16px;border-bottom:1px solid var(--line)}
.stage .top b{color:var(--heading)}.acts{display:flex;gap:10px}
.switch{border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);padding:20px 22px;margin:0 0 18px}
.switch :is(h3,h4){margin:0 0 6px;font-size:20px}.switch .head-of{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;align-items:start}
.switch .head-of>div{flex:1 1 300px}
.now{display:none}.js-off .now{display:block}
.op .toggle{display:inline-flex;align-items:center;gap:12px;background:none;border-color:transparent;padding:0 4px;white-space:nowrap}
.toggle i{width:52px;height:30px;border-radius:15px;border:2px solid var(--soft);position:relative;flex:none}
.toggle i::after{content:"";position:absolute;top:4px;left:5px;width:18px;height:18px;border-radius:50%;background:var(--soft)}
.toggle[aria-checked=true] i{background:var(--good);border-color:var(--good)}.toggle[aria-checked=true] i::after{left:25px;background:var(--surface)}
.sides{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;margin:14px 0 12px}
.side{border:1px solid var(--line);border-radius:min(var(--radius),8px);overflow:hidden;margin:0}
.side img{display:block;width:100%;height:auto;background:var(--paper)}.side pre{border-radius:0;margin:0}
.side figcaption{margin:0;padding:9px 12px;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;color:var(--ink);max-width:none}
.side.is{outline:3px solid var(--accent);outline-offset:-1px}
.side .badge{visibility:hidden}.side.is .badge{visibility:visible}
.switch dl{display:grid;grid-template-columns:auto 1fr;gap:4px 18px;font-size:15px;margin:0}.switch dd{text-align:left;font-weight:400}
.tune{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:22px}
.tune label{display:block;font-weight:600;color:var(--heading);margin:0 0 6px}.tune .field{margin-bottom:22px}
.op .tune input{width:100%}.op .tune input[type=range]{padding:0;border:0;background:none;accent-color:var(--accent)}
.field output{font:var(--heading-weight) 22px var(--font-heading);color:var(--heading)}
.op .hint{font-size:14px;color:var(--soft);margin:6px 0 0}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px}
.sample{border-top:1px solid var(--line);padding:12px 0}.sample:first-child{border-top:0;padding-top:0}
.sample b{font-size:14px;color:var(--soft);display:block}.sample p{font-size:18px;color:var(--heading);margin:0;white-space:pre-wrap}
.board{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px}
.col{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px}
.col :is(h3,h4){margin:0;font-size:18px}.col>p{font-size:14px;color:var(--soft);margin:0 0 10px}
.col.over{outline:3px dashed var(--accent);outline-offset:-3px}
.col ol{list-style:none;padding:0;margin:0;display:grid;gap:10px;min-height:64px;align-content:start}
.card{background:var(--ground);border:1px solid var(--line);border-radius:min(var(--radius),8px);padding:12px 14px;max-width:none}
.card[draggable=true]{cursor:grab}.card.moved{border-left:5px solid var(--accent)}
.card b{display:block;color:var(--heading);line-height:1.3}.card p{font-size:15px;line-height:1.4;margin:4px 0 10px}
.card .acts{gap:8px}.op .card select{flex:1;padding:0 8px}.op .card button{padding:0;width:44px}
.choice{margin-top:26px;border-top:1px solid color-mix(in srgb,currentColor 25%,transparent);padding-top:20px}
.choice h3{margin:0 0 8px}
.choice textarea{display:block;width:100%;font:14px/1.55 var(--font-code);background:var(--surface);color:var(--ink);border:1px solid var(--soft);border-radius:min(var(--radius),8px);padding:14px 16px;margin:12px 0;resize:vertical}
.choice .acts{align-items:center;flex-wrap:wrap}
@media(max-width:819.98px){.tune{grid-template-columns:minmax(0,1fr)}}
@media(max-width:639.98px){.board{grid-template-columns:minmax(0,1fr)}.switch{padding:16px}.sides{gap:10px}.side figcaption{padding:8px}.stage .top{padding:12px}}
@media(prefers-reduced-motion:no-preference){.toggle i::after{transition:left .15s}}
@media print{[data-js],.stage iframe,.op .toggle{display:none!important}.stage img[hidden]{display:block!important}.now{display:block}
.card,.sample,.field{break-inside:avoid}.choice textarea{border:0;padding:0;field-sizing:content}}
"""
