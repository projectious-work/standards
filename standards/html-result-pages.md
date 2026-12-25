# HTML result pages

## Purpose and scope

This standard defines when an agent or a person presents a result of their work as
an HTML page, and what makes such a page good: a comparison, a plan, the
walk-through of a change, an explanation, a report, a prototype to try, or a small
editor for one decision. The reader opens it once or for a few days, not as a
product.

- **HTM-001** A page that ships to users, such as a product interface, a
  documentation site, or a website, is not a result page. It follows the
  [user-interface standard](user-interface-design.md) and the
  [documentation strategy](open-source-documentation-strategy.md) in full. For a
  result page, the rules on the product design file, the brand breakpoints, and the
  evidence of a user-interface change do not apply; `UID-008`, `UID-025` to
  `UID-027`, and `UID-037` to `UID-039` do.
- **HTM-002** The page for the approval of a specification is made by the command of
  `SDD-052` and never written by hand.

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/b297e1b84b6d8f72db99700f8cde033fdb387d03); see
[README](README.md#conventions).

## Principles

- **HTM-003** A result SHOULD become an HTML page when the reader has to compare
  things side by side, see a structure or a flow, find a way through long material,
  judge a look or a movement, or sort and tune many items. A short answer stays in
  the conversation. A text that people edit or that is versioned stays in Markdown.
  A format the person asks for wins.
- **HTM-004** A page serves one reader and one purpose. Before building it, name who
  reads it and what they should know, decide, or do afterwards.
- **HTM-005** A page is a view, not a source. A decision, requirement, or number that
  lasts beyond the page stands in the repository or the ticket. A result page is not
  committed unless a standard asks for it, because its changes are hard to review.

## Rules

### Form

- **HTM-006** The form follows the purpose of the reader. A page SHOULD contain what
  its row names:

  | The reader wants to | Form | It contains |
  |---|---|---|
  | choose between options | options side by side, with the same content and criteria | the price of each option, a recommendation with its reason |
  | judge a plan | the decisions most likely to change first, then the steps | the flow of data, risks, open questions with who decides |
  | review a change | walk-through, the riskiest file first | purpose, before and after, notes beside the lines they concern, a severity in words |
  | understand code or a concept | one main path first, details behind it | a drawing, a worked example, terms explained where they occur |
  | judge a look or a movement | the real thing, live, in its variants | controls only for the open values, the current values as text to copy |
  | follow a state or an incident | report, deviations first | date of the data, a timeline, next steps with their owner |
  | sort or tune many items | editor for this one data set | a proposal as the start, reset, export (`HTM-016`) |
  | present to a group | slides, one statement each | arrow keys and visible buttons, a view that prints |

### Structure

- **HTM-007** The first screen MUST say what the page is about, the main result, and
  what the reader is asked to do, or that nothing is asked (*BLUF*).
- **HTM-008** The page names the date, the version of what it describes (for example a
  commit), and links its sources. Statements about something existing carry the labels
  of `EVD-007`.
- **HTM-009** Details MAY stand behind a fold whose label says what it holds. Risks,
  errors, open points, and what the reader has to decide MUST NOT be folded away
  (`UID-002`).
- **HTM-010** What the reader compares stands side by side in columns of equal width.
  A note stands beside the thing it explains. An ID that stands for a text appears
  together with that text.
- **HTM-011** From about five sections upwards, the page has a table of contents with
  links, and each section has a stable `id`, so that a comment or a link can point to
  it.

### Technique

- **HTM-012** A page MUST be one HTML file with its styles, scripts, and drawings
  inside. It loads nothing from the network, so that it opens offline, looks the same
  next year, and tells no third party who reads it. If it needs live data or a
  library that is too large to embed, it says so and shows what is missing when the
  request fails.
- **HTM-013** The content MUST be readable without JavaScript. A script only adds
  interaction. An editor or a prototype that cannot work without a script says so.
- **HTM-014** Drawings are inline SVG or HTML with real text, at a size that can be
  read without zooming; screenshots are the only raster images. A drawing has a text
  that says the same.
- **HTM-015** Colors, fonts, and spacing come from the product design file or the
  brand, if there is one. Otherwise the page uses a system font, neutral colors, and
  one accent. It works in light and dark, from 320 CSS pixels upwards, and in print;
  wide tables and code scroll in their own frame, not with the page, and the name of a
  table row stays in sight.

### Interaction

- **HTM-016** A control exists only if the reader has to try or decide something with
  it. A page on which the reader decides MUST offer the result as text to copy,
  written so that an agent or a colleague understands it without the page, and shown
  in a visible field in case copying is blocked. It says that nothing is saved or
  sent.
- **HTM-017** Everything works with the keyboard. Dragging has a second way, such as
  buttons or a list to choose from.

### Safety and handover

- **HTM-018** Text from files, tickets, logs, or users MUST be escaped before it goes
  into the page, also inside a `<script>` element (`SEC-030`). In scripts, use
  `textContent`, not `innerHTML`.
- **HTM-019** A page has the highest data class of its sources (`SDC-010`). It
  contains no secrets, and a service for hosting pages receives it only if it may
  receive that class (`SDC-026`). It stays private to the person who asked for it;
  only a person makes it visible to more people (`WRK-003`).
- **HTM-020** The agent hands over the file, or a private page where the environment
  offers one, with one sentence that gives the main result. A new version keeps the
  same address and says what changed.
- **HTM-021** A page costs several times the tokens of the same text. Summarize large
  data instead of embedding all of it, leave out decoration and controls nobody needs,
  and change an existing page in place instead of writing it again.

## Starting point

This frame meets `HTM-012` to `HTM-017`. Replace the content, take the colors from the
brand if there is one, and delete what the page does not need.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>What the page is about</title>
<style>
:root { color-scheme: light dark;
  --bg: light-dark(#fff, #16181b); --ink: light-dark(#1b1d20, #e8e9eb);
  --soft: light-dark(#565b63, #a9aeb6); --line: light-dark(#c9cdd3, #43484f);
  --panel: light-dark(#f3f4f6, #212429); --accent: light-dark(#0b5a72, #7cc7de); }
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 1.0625rem/1.55 system-ui, sans-serif; }
main { max-width: 68rem; margin: auto; padding: 1.5rem 1rem 4rem; }
p, li { max-width: 70ch; }
a { color: var(--accent); }
.meta { color: var(--soft); }
.sides { display: grid; gap: 1.5rem; grid-template-columns: repeat(auto-fit, minmax(min(18rem, 100%), 1fr)); }
.frame { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
th, td { border-bottom: 1px solid var(--line); padding: .5rem .75rem .5rem 0; text-align: left; vertical-align: top; }
tbody th { position: sticky; left: 0; max-width: 40vw; background: var(--bg); }
pre, textarea { background: var(--panel); color: inherit; padding: .75rem; border: 1px solid var(--line); }
textarea { width: 100%; font: .9375rem/1.5 ui-monospace, monospace; }
button { font: inherit; min-height: 2.75rem; padding: 0 1rem; }
:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }
@media print { nav, button { display: none; } }
</style>
</head>
<body>
<main>
  <h1>The main result as a sentence</h1>
  <p>What it means for the reader, and what they are asked to do.</p>
  <p class="meta">State of 2026-01-31, commit <code>abc1234</code></p>

  <h2 id="options">The options</h2>
  <div class="sides">
    <section><h3>Option A</h3><p>What it gives and what it costs.</p></section>
    <section><h3>Option B</h3><p>The same points in the same order.</p></section>
  </div>

  <h2 id="data">The data</h2>
  <div class="frame" tabindex="0" role="region" aria-labelledby="data">
    <table><thead><tr><th scope="col">Topic</th><th scope="col">Before</th><th scope="col">After</th></tr></thead>
      <tbody><tr><th scope="row">…</th><td>…</td><td>…</td></tr></tbody></table>
  </div>

  <h2 id="result">Your decision as text</h2>
  <p>Nothing is saved or sent. Copy the text into your reply.</p>
  <textarea id="out" rows="4" readonly aria-labelledby="result">Decision: option A</textarea>
  <p><button type="button" id="copy">Copy</button> <span id="said" role="status"></span></p>
</main>
<script>
document.getElementById("copy").addEventListener("click", async () => {
  const out = document.getElementById("out"), said = document.getElementById("said");
  try { await navigator.clipboard.writeText(out.value); said.textContent = "Copied"; }
  catch { out.focus(); out.select(); said.textContent = "Selected. Copy with the keyboard."; }
});
</script>
</body>
</html>
```

## Verification

- **HTM-022** Before handover, the author opens the page in a browser and checks:
  1. in light and dark, at 390 and 1,440 CSS pixels: nothing is cut off, overlaps, or
     scrolls sideways outside its frame;
  2. offline: no failed request and no message in the console;
  3. each control, once with the keyboard only, and the exported text;
  4. each number and quotation against its source.

  Without a browser, the handover says that the page was not looked at.
- **HTM-023** The author then reads only the first screen. If it does not answer the
  purpose of `HTM-004`, the order changes, not the decoration.
- **HTM-024** A page that supports a decision that is hard to reverse SHOULD be read
  before handover by a person or an agent that did not write it, who says what it asks
  for.

## Agent briefing

> A result becomes one self-contained HTML file when the reader must compare,
> follow a structure, judge a look, or sort many items; else text. One reader, one
> purpose; form from the table (`HTM-006`). First screen: result and what is asked.
> Never fold risks. No network, readable without scripts, light, dark, 320 px,
> keyboard. Decisions export as text. Escape foreign text; keep private. Check in a
> browser. The page is a view: decisions live in the repository.
