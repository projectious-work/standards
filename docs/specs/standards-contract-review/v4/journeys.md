# standards-contract-review: acceptance journeys (feature, v4)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`.

## V1 A person approves a change

1. An agent drafts a new version of a concept, an architecture, and a feature, and asks for approval: the
   person gets one page for all three and a message in their language (`STV-013`, `STV-014`, `STV-017`).
2. The page starts with the title and one paragraph. Then come what changes, what it looks like, what is open,
   the main risks, and what the person decides, each once, with the rows grouped by contract (`STV-021`,
   `STV-053`, `STV-066`).
3. The contract is below, between two marks for its beginning and its end; one sentence says what
   the approval covers (`STV-024`). The person follows the citation of a promise and reaches the requirement
   (`STV-068`).
4. The person approves in their own words. The agent records the approval with the fingerprints of the request
   in the pull request. After the freeze, `sha256sum FREEZE.sha256` gives the same values (`STV-015`,
   `STV-020`).
5. One word of a requirement changes after the approval: the fingerprint differs, and the person is asked
   again (`STV-015`).

## V2 The content decides the parts

1. All questions are answered with no: the page has the five parts that are always there, the reason for the
   answers, and the contract, and no other part (`STV-053`, `STV-067`). Without a screen, an example of the output as fenced
   code is enough for the part `look` (`STV-010`).
2. `module = true`: the page shows the inside of the building block, and also the building blocks and the
   context, because the first needs them (`STV-053`). `SPEC.toml` without the view `context`: `specs.views`
   (`STV-006`).
3. `data = true` in a new product: the part `migration` is there and says in one row that nobody has to do
   anything (`STV-057`).
4. `options = true` with three options: they stand side by side with the same criteria, one marked as
   recommended (`STV-058`). With `plan = true` the steps stand on a timeline, and each open point names its step
   (`STV-059`).
5. A question without an answer; `network = false` without a reason; an architecture with
   `architecture = false`: `specs.answers` each (`STV-054`, `STV-055`).
6. `costs = false` and a section `Costs`; `costs = true` and none: `specs.summary` each (`STV-056`).
7. The end of the details lists the 19 questions with their answers and reasons (`STV-067`).
8. `network = "<reason>"` and a view of the kind `network`: `specs.views` (`STV-006`). `network = true` alone: the
   context is needed; an entry `none` with a reason is enough for it (`STV-057`).
9. A bundle without a rulebook: `check-specs` has no finding of this feature, `spec-page` exits 1
   `page.no-rulebook` (`STV-071`).

## V3 A draft is incomplete

1. No `summary.md`, a missing section, an empty section, or two sections in the wrong order: `check-specs`
   exits 1 `specs.summary` (`STV-001`, `STV-032`).
2. `Promises` as a list instead of a table; `What you decide` with a table that has no row: `specs.summary` each
   (`STV-003`, `STV-004`, `STV-032`). A promise without a citation, or with an ID that `requirements.md` does
   not define: `specs.promise` (`STV-004`).
3. No image under `What it looks like`, four images, screens but none of them shown, an alternative, or a file
   that is not listed: `specs.summary` each (`STV-010`).
4. A view whose file is missing, lies outside the version, is a link, has another type, or is too large:
   `specs.view-file` each (`STV-032`, `STV-037`).
5. Two options, both recommended, or one without a point against: `specs.summary` each (`STV-058`). An open
   point without a step although there is a plan: `specs.steps` (`STV-059`).
6. An overview without `Risks`; a section without text; a risk with the level `huge`; an open point without a
   date: `specs.sections` each. `None, because ...` under `Open points`: no finding (`STV-039`, `STV-041`).
7. A requirement that the table `Verification` leaves out, a method `trust`: `specs.verification` each. A
   range that includes the requirement: no finding (`STV-042`).
8. 201 words in one section: a warning, exit 0 (`STV-033`).
9. A version frozen before this feature has none of this: no finding, with and without `--base` (`STV-031`). A
   version frozen on the branch but not at the base: findings as for a draft (`STV-031`).

## V4 Drawings

1. A drawing with a person, the product, and a new box becomes an SVG picture. The new box has a thicker frame
   and the word "new" (`STV-060`, `STV-061`, `STV-062`).
2. Longest allowed names and texts that fit their lines, 12 nodes, 20 links: every text stays in its box and no line crosses a box
   (`STV-061`).
3. Two nodes in one cell, a link to an unknown node, a link that would run through a third box, two texts in one
   gap, a word of 30 characters, 13 nodes, column 5, a field `color`: `specs.drawing` each (`STV-060`, `STV-061`).
4. A network drawing without a port: `specs.drawing`. With all fields: the table is open and shows direction,
   protocol, port, sign-in, data, and trust boundary (`STV-062`).
5. A sequence drawing shows one lane per participant and the messages in their order (`STV-060`, `STV-061`).

## V5 Another look, the same content

1. The same version with the neutral theme and with a company theme: after the style sheet, its hash in the Content
   Security Policy, the logo, and the line that names the theme are taken out, both pages are the same byte for byte (`STV-063`, `STV-070`).
2. Without `theme.file` the page is neutral; with it, it has the colors, typefaces, and logo of the file
   (`STV-064`).
3. A role is missing; a light gray text on white; a color `red;} body{display:none`; a typeface outside the
   directory; a logo that is a link: exit 1 `theme.invalid`, no page (`STV-065`, `STV-069`, `STV-037`).

## V6 The page shows what really changed

1. A requirement is added, one changed, one removed: the page shows each with old and new text (`STV-023`).
2. `CHANGES.md` leaves out the changed one: the page marks it (`STV-023`).
3. A `v1`: the page has no part `wording` (`STV-023`).
4. A version frozen before this feature: the page shows what it has, with `notice.earlier` where something is
   missing, its Mermaid diagrams as the images it holds, and the full contract. A version frozen with an older
   rulebook: a new question is listed as `not asked` (`STV-038`).
5. Seven risks, two of them high: the high ones stand first, five are open and all seven stand in the fold; the
   sentence above names the numbers (`STV-044`).
6. A requirement that is only wrapped differently does not appear as changed (`STV-023`).
7. An alternative stands apart and is marked as not chosen; a view that no part shows stands in the contract
   (`STV-022`).

## V7 Findings and translation

1. `--findings` with a Markdown file: the part `review` shows its text. Without the option, the header says that
   no findings were handed in (`STV-025`).
2. `--translation` with a German summary: the page shows its sections, marked and with `lang="de"`, and the
   original in the contract (`STV-026`, `STV-028`).
3. A translation with a missing section or a changed citation: exit 1 `page.translation`, no page (`STV-026`).
   The same for a version without a summary (`STV-026`).

## V8 The page is safe and usable

1. A requirement with `<script>`, a link with `javascript:`, a drawing with `</text><script>`, and an SVG with a
   script: the text is visible, nothing runs, the link is plain text (`STV-027`, `STV-030`, `STV-036`).
2. Open the page without a network: it is complete, and the browser reports no request (`STV-029`).
3. View it at 320 and 1,440 pixels, light and dark, with the keyboard only, and in print: every part is
   readable, and nothing but code, drawings, and images scrolls sideways (`STV-028`).
4. The table of contents has four groups, each with its heading: beside the text at 1,440 pixels, four columns
   at 820, two at 390. No group is broken over two columns (`STV-045`).
5. At 390 pixels each table row is a block with the column names. At 1,440 pixels before and after have the same
   width (`STV-049`, `STV-050`, `STV-052`).
6. Only the parts marked as folded are folded, no requirement and no part of the essentials is, and print shows
   everything (`STV-051`).
7. Two runs give the same bytes on Linux, macOS, and Windows, and `git status` shows no change (`STV-018`).
8. An unknown version: exit 1 `page.unknown`. No version, or the same one twice: exit 2 (`STV-017`,
   `STV-019`).
9. Five versions with 100 requirements each: the page is there within 10 seconds (`STV-046`).

## V9 The rules are in the bundle

1. The skill for specifications tells an agent the questions, the parts, the formats, and the page
   (`STV-035`).
2. The diagram rules name the views `flow` and `network` and the drawing as their form in a specification
   (`STV-035`).

## V10 The reader operates the page

1. A version with a prototype, two switches, two values, and six tasks: the parts stand among the essentials and show
   the proposal; the text at the end says for each choice that it is as proposed (`STV-072`, `STV-078`).
2. The reader chooses *Start*: the prototype replaces the still picture and runs. *Stop* brings the picture back
   (`STV-073`).
3. They turn a switch, move the number, change the text, and move a card, each with the keyboard only, the card also by
   dragging: the parts say *changed*, the examples and the running prototype follow, and the text marks each
   change (`STV-072`, `STV-075`, `STV-076`, `STV-077`, `STV-073`).
4. *Back to the proposal* in each part: the text is the one of step 1 (`STV-072`).
5. The reader enters `<b>{x}</b>` as a text: it appears literally everywhere (`STV-030`, `STV-076`).
6. They hand back changed choices: the agent makes them the proposal of the version, has it reviewed, and shows a new
   page with another fingerprint. Without changes, "approved" is enough (`STV-080`).
7. The page without scripts shows the whole proposal, no control, and one sentence on how to change it. In print it shows
   the choices as they are at that moment, also without controls (`STV-079`).
8. Two versions with switches on one page: the text has one block for each, with its own fingerprint (`STV-078`).
9. The browser refuses to copy: the text is selected, and a sentence says so (`STV-078`).
10. A translation in which a start value or a column of the board differs: `page.translation` (`STV-026`).

## V11 The prototype stays in its frame

1. A prototype that tries to read the page, storage, and cookies, to open a window, to leave the page, to send a form, to
   load a file, a picture, a frame, and a script with the hash that the policy lists, to connect, also with WebRTC and from a frame inside its frame, to write to the
   clipboard after a click in both ways that browsers offer, and to open an address in its own frame: no request and no packet arrives, and the page, the
   clipboard, and the choices stay as they are; the same with `--hosted` (`STV-074`, `STV-081`). The same if the program declares functions named `Document`, `navigator`, and `clientInformation`, and if an image in the elements, or in a frame that the program makes, has the name `__proto__`. Announcing an address
   (`preconnect`) and a link to a name may cause an empty connection or a lookup, and a policy that the program adds with
   an address for reports a request; the test records in which browser.
2. It sends messages to the page: nothing happens (`STV-073`).
3. A page without an operated part contains no `script` element (`STV-030`). Two pages with different versions hold
   the same script of the tool (`STV-030`).
4. `--hosted`: only the policy of the page differs, and a page service that adds a script for comments can run it
   (`STV-081`, `STV-047`).
5. The program contains `</script`, or the elements contain `<script>` or `onclick`: `specs.prototype`. A second
   prototype, no still picture, or 200,001 bytes: `specs.views` or `specs.view-file` (`STV-073`, `STV-037`).

## V12 An operated part is incomplete

1. `flags = true` and a switch with one picture, without `Removed`, or with a key that is there twice: `specs.summary`
   each (`STV-075`). `backlog = true` and a task in the column `Soon`: `specs.summary` (`STV-077`).
2. `tuning = true` without `values.toml`; a start value outside its limits; a value that no example uses; the file
   although the answer is no: `specs.values` each (`STV-076`, `STV-056`).
3. A version without an answer to the four optional questions: no finding, and the list of answers says *not answered*
   (`STV-054`, `STV-067`). A file `values.toml` in it has no effect, and the
   contract on the page says so (`STV-024`).
4. A bundle whose rulebook has the 15 questions of version 2 only: everything works as before; `flags = true` is an
   unknown question there (`STV-053`).

## Verification

The journeys above are the acceptance tests. Unit tests cover the cases of each message.

| Requirements | Method | Proof |
|---|---|---|
| `STV-053`, `STV-054`, `STV-055`, `STV-056`, `STV-057`, `STV-067`, `STV-071` | test | V2 |
| `STV-058`, `STV-059` | test | V2, V3 |
| `STV-001`, `STV-003`, `STV-004`, `STV-006`, `STV-010`, `STV-031`, `STV-032`, `STV-033`, `STV-037`, `STV-039`, `STV-041`, `STV-042` | test | V3 |
| `STV-060`, `STV-061`, `STV-062` | test, inspection | V4, and a look at each drawing in a browser |
| `STV-063`, `STV-064`, `STV-065`, `STV-069`, `STV-070` | test | V5 |
| `STV-002`, `STV-005`, `STV-009`, `STV-011`, `STV-040`, `STV-043` | inspection | reviewer (`STV-012`) |
| `STV-007` | test | unit tests of `specs.view-file` |
| `STV-003`, `STV-010`, `STV-058` | inspection | reviewer, for what a tool cannot see (`STV-032`) |
| `STV-012` | inspection | findings in the review record |
| `STV-013`, `STV-014`, `STV-015` | demonstration | V1 |
| `STV-016` | inspection | text of the Git standard is unchanged |
| `STV-017` | test | V1, V8 |
| `STV-018`, `STV-019`, `STV-027`, `STV-029`, `STV-030`, `STV-036`, `STV-045`, `STV-046`, `STV-049`, `STV-050`, `STV-051`, `STV-052` | test | V8 |
| `STV-020`, `STV-021`, `STV-024`, `STV-066`, `STV-068` | test | V1 |
| `STV-022`, `STV-023`, `STV-038`, `STV-044` | test | V6 |
| `STV-025`, `STV-026` | test | V7 |
| `STV-028` | test, demonstration | V8, automated accessibility check, and a pass by keyboard and screen reader |
| `STV-034` | inspection | code review |
| `STV-035` | inspection | V9 |
| `STV-072`, `STV-073`, `STV-075`, `STV-076`, `STV-077`, `STV-078`, `STV-079` | test | V10, in a browser |
| `STV-030`, `STV-037`, `STV-074`, `STV-081` | test | V11, in Chrome, Firefox, and Safari or their engines |
| `STV-053`, `STV-054`, `STV-056`, `STV-075`, `STV-076`, `STV-077` | test | V12 |
| `STV-072` | inspection | reviewer (`STV-012`) |
| `STV-080` | demonstration | first approval in which the reader changes something |
| `STV-047` | demonstration | first approval after the release |
| `STV-048` | demonstration | trial with two people, recorded in the development note of RM-47 |
