# standards-contract-review: requirements (feature, v4)

Normative, *EARS* style. IDs `STV-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v13` (`STA-NNN`). Terms of the basis apply. Additional terms: **version** = a directory
`docs/specs/<slug>/v<N>/`; **part** = a section of the page that the rulebook lists; **rulebook** = the list of
parts, questions, and dependencies; **answer** = the yes or no of a version to a question; **view** = a diagram
or a screen design; **drawing** = the data file of a diagram; **theme** = the file with colors, typefaces, and
logo; **reader** = the person who is asked to approve; **page** = the output of `spec-page`; **new version** = a
draft, or with `--base` a version that is not frozen at the base; **operated part** = one of the parts
`prototype`, `flags`, `tuner`, and `priority`, in which the reader changes something; **choice** = what an operated
part shows at the moment; **proposal** = the choices that the version itself names; **frame** = the sealed area in
which a prototype runs. `interfaces.toml` holds the rulebook, the
formats, the limits, the output, and the messages; this file cites their `id`s.

## Choice of the parts

- **STV-053** The rulebook SHALL be a file in the format `rulebook-file` with the parts `block.*`. The parts
  `changes`, `look`, `open`, `risks`, and `decide` SHALL be on every page. Every other part SHALL be there if its
  question is answered with yes, or if a part that is there needs it, directly or through others. The part
  `review` has no question: it SHALL be there if `--findings` is given. A rulebook MAY leave out operated parts
  together with their questions; a version in such a bundle then cannot have these parts. The rulebook SHALL NOT
  name an operated part as something that another part needs.
- **STV-054** `SPEC.toml` of every version SHALL answer each question of the rulebook in the format `answers`.
  An answer is about what this version changes compared with the previous one, or, in a `v1`, with the state
  without it. A no to a question that `rulebook.reasons` names SHALL have a reason; these are all questions that
  bring a diagram, and the question about what stops working. A question that `rulebook.optional` names MAY stay
  without an answer, which counts as no; these are the questions of the operated parts, and the tool holds this list.
- **STV-055** A version of the kind `architecture` SHALL answer the question `architecture` with yes.
- **STV-056** A part that is there SHALL have its content in the version, in the format that the rulebook names
  for it. A section of `summary.md` that belongs to a part that is not there SHALL be an error, so that content
  and answers cannot contradict each other.
- **STV-057** A part that is there only because another part needs it, and that has nothing to say, SHALL say so: in
  one row of its table, or, where its source is a view, with an entry `none` and the reason in place of the
  view.

## Summary

- **STV-001** Every version SHALL contain `summary.md` in the format `summary`: a level-1 title, `In short`, one
  level-2 section for each part whose source it is, in the order of the rulebook, then `Promises` and
  `The contract in prose`, none empty.
- **STV-002** All sections of `summary.md` except the last SHALL be written for a reader who does not know the
  code. They SHALL explain each technical term they cannot avoid, and they SHALL contain no rule ID or
  requirement ID except the citations of `STV-004`. A view shown on the page SHALL suit the same reader and show
  no ID of the repository; invented IDs of an example are allowed.
- **STV-003** `What changes` SHALL compare the state before with the state after, one row per topic.
  `What you decide` SHALL name every breaking change, cost, accepted risk, and rejected main alternative that the
  version adds, and every decision that is still open, one row per point; if there is none, one row SHALL say so.
- **STV-004** `Promises` SHALL be a table of what the user of the result can rely on, with one promise per row
  and at least one row. Each row SHALL cite at least one requirement that `requirements.md` of the version
  defines (format `requirement`).
- **STV-005** `summary.md` SHALL be non-normative. Where it contradicts `requirements.md` or the interface
  catalog, those SHALL apply, and the contradiction SHALL be a finding that blocks the freeze.
- **STV-058** The part `options` SHALL describe two to four options in the format `options`: each with at least one point
  for and one against, all with the same further criteria, exactly one recommended. If the options differ in what
  a person sees, each SHALL have a picture.
- **STV-059** If the part `milestones` is there, each step SHALL name its result, and each open point SHALL name
  in `By when` the step before which it has to be settled. A date SHALL stand in the plan only if it is promised.

## Required sections

- **STV-039** Every version SHALL contain the sections of the format `sections`, each with content. A section
  that does not apply SHALL say so and why in one sentence. Further sections MAY stand beside them. For
  `Risks`, `Open points`, and `Verification` the rules of `STV-041` and `STV-042` apply instead. Names of
  sections and columns, levels, methods, states, and the word `None` SHALL be English in every
  `writing.language`.
- **STV-040** `Success criteria` SHALL name results that can be measured or observed after the release, and
  how. `Scope and non-goals` SHALL name what a reader could expect and does not get. `Release and rollback`
  SHALL name what existing users have to do, and how the change can be taken back.
- **STV-041** `Risks` and `Open points` SHALL each hold one table in the format `risks` or `open-points`, or
  no table and a first paragraph whose first word is `None`. Other text MAY stand before and after the table.
  An open point that could change a requirement SHALL block the freeze (`SDD-011`); any other SHALL name who
  decides and by when.
- **STV-042** `Verification` SHALL be a table in the format `verification` that names, for each requirement
  the version defines, at least one method and the proof: an acceptance journey, a test layer, or a review
  step. The journeys SHALL cover the normal case, the limits, and the failures of what the version adds. Every
  version SHALL have this table.
- **STV-043** `Quality` SHALL state the quality requirements with a measurable value, each under its *ISO/IEC
  25010* characteristic (`SDD-019`).

## Views and drawings

- **STV-006** `SPEC.toml` of every version SHALL list its views as `[[view]]` tables in the format `view`. For
  each part that is there and whose source is a view, it SHALL hold at least one view of the kind that the
  rulebook names, or the entry `none` of `STV-057`. A view whose kind belongs to a part that is not there SHALL be
  an error. The kinds `state`, `deployment`, and `screen` belong to no part.
- **STV-007** A view SHALL have a title, a caption, and a text alternative (`alt`). Its `file` SHALL be a drawing
  for a diagram, and an image or a text capture for a screen.
- **STV-060** A drawing SHALL be data in the format `drawing` or, for the kind `sequence`, `drawing-sequence`:
  what stands in the picture, where, and what connects it. It SHALL contain no color, typeface, or size.
- **STV-061** The command SHALL draw a drawing as SVG with text that can be selected, by the fixed arrangement of
  `drawing.arrangement`. Everything the drawing marks as new SHALL be recognizable without color, by a thicker
  frame or line and the word "new" at the box or in the text of the line. By this arrangement no box lies on
  another, no line runs through a box that it does not connect, no two texts of lines lie on each other, and every
  text has room in its box; a drawing that breaks this SHALL be an error. Drawings SHALL use the typefaces of the
  system, not those of the theme, so that this does not depend on the theme.
- **STV-062** Below each drawing the page SHALL show its connections as a table, folded; for the kind `network`
  the table SHALL be open and show direction, protocol, port, who signs in how, which data flows, and
  whether the connection crosses a trust boundary.
- **STV-010** The part `look` SHALL show one to three views of the version in the format `look`, none of them an
  alternative. If the version has screen designs, at least one of them SHALL be among these. If a version changes
  something that a person sees today, one of them SHALL have the picture of the state before (`before`); the page
  SHALL show both side by side with the same width. Without a screen, the part SHALL show the drawing that
  gives the best overview, or an example of the output or use as fenced code.
- **STV-009** If a version changes what a person sees, it SHALL contain screen designs of each new or changed
  view, terminal output included. A `feature` version without a screen SHALL have an entry `none` for `screen` with
  the reason; it is allowed only where no person sees the result.
- **STV-011** An alternative that was not chosen (`SDD-013`) SHALL have `alternative = true`. Screen designs
  SHALL show invented data only.

## Parts that the reader operates

- **STV-072** An operated part other than `prototype` SHALL first show the proposal. The reader SHALL be able to change it in
  the page and to go back to the proposal with one button. The part SHALL say in words whether something was changed, and
  link to the text of `STV-078`. In every operated part everything SHALL work with the keyboard; dragging SHALL have a
  second way. An operated part SHALL NOT be the only place that says something the contract depends on:
  `requirements.md` SHALL state the same start values, texts, and numbers.
- **STV-073** The part `prototype` SHALL show exactly one view of the kind `prototype` in the format `prototype`: a
  small program that shows an interaction or a movement with invented data. It SHALL first show the still picture of
  the view. Its program SHALL start only when the reader chooses *Start*, and *Stop* SHALL remove it. The part SHALL
  say that the prototype explains the contract, and that the contract applies where they differ.
  The page SHALL hand the present choices of `flags` and `tuner` of a version to its prototype when that
  starts and at each change, as `prototype.values` defines. The page SHALL NOT react to any message from a prototype.
- **STV-075** The part `flags` SHALL show each switch in the format `flags`: what it does, a picture for off and one
  for on, side by side with the same width, its start value, and when the switch is removed. The reader SHALL
  choose the start value; the chosen side SHALL be marked by more than color.
- **STV-076** The part `tuner` SHALL show the texts and numbers of the file in the format `values`, each as an input
  within its limits, and beside them, below 820 CSS pixels under them, every example of the file with the present
  values put in. The examples SHALL follow each change at once. A value SHALL always be shown as text.
- **STV-077** The part `priority` SHALL show the tasks in the format `priority` as cards in the columns `Now`,
  `Next`, `Later`, and `Not`, in the order of the table. The reader SHALL be able to move a card to another column and
  up and down inside one, by dragging and by controls at the card.
- **STV-078** If an operated part other than `prototype` is there, the part `decide` SHALL end with all choices as one
  text in the format `choices`, in a field from which it can be selected, with a button that copies it. The text SHALL
  mark each choice as proposed or changed and name the version and its fingerprint. The page SHALL say that it
  neither saves nor sends the choices, and that the text alone is no approval.
  If the browser refuses to copy, the page SHALL select the text and show `notice.copy-refused`.
- **STV-079** Without a script, and in print, each operated part SHALL show its choices without controls: the still
  picture, both pictures of each switch with its start value, the values with their examples, and the tasks in their
  columns. Without a script these are the proposal, and one sentence SHALL say how to change it.

## Theme

- **STV-063** The page SHALL take every color, corner radius, logo, and named typeface from a theme in the format
  `theme`; only the names of generic families and of system typefaces as a fallback stand in the command. A version
  SHALL contain none of these values. Two themes SHALL give the same content in the same order.
- **STV-064** The theme SHALL be the file that `theme.file` in `standards.toml` names, else the neutral theme of
  the bundle. The standards SHALL contain no brand value of a company.
- **STV-065** The command SHALL refuse a theme with a missing or unknown role, a value outside the format, a file
  that is missing or too large, or a contrast below the values of `theme.contrast`, in light or in dark
  (`theme.invalid`). It SHALL then print no page.

- **STV-070** The end of the page SHALL name the theme, its path, and the SHA-256 over the theme file and the files
  it names, so that a reviewer can see whether it is the approved one.
- **STV-071** In a bundle without a rulebook, `check-specs` SHALL give no finding of this feature, and `spec-page`
  SHALL report `page.no-rulebook`. In a bundle without a neutral theme and a repository without `theme.file`,
  `spec-page` SHALL report the same.

## Review

- **STV-012** Before a person is asked to approve a new version, a reviewer under the rules of `SDD-026` to
  `SDD-028` SHALL compare the answers, the summary, and the views with the contract: every answer is right, every
  promise is kept by the requirements it cites, `What you decide` is complete (`STV-003`), pictures of the state
  before and of the options are there where `STV-010` and `STV-058` ask for them, and nothing goes beyond the
  contract. The reviewer SHALL run a prototype, compare it with the requirements, and read its program. A wrong no
  SHALL be a finding that blocks the freeze. A question of `rulebook.optional` without an answer that calls for a yes
  SHALL be a remark that blocks nothing. On the small-change path (`SDD-002`) the author
  SHALL do this comparison. A change of a theme SHALL be reviewed like a change of a contract, its typefaces and
  its logo included.
- **STV-013** When an agent asks a person to review or approve one or more versions, it SHALL hand over one
  page made by `spec-page` from a work tree in which these versions are committed and unchanged. This SHALL
  include the small-change path, where the page accompanies the request to merge.
- **STV-014** The message with the page SHALL say in the language of the reader what the contract is about,
  what changes, and what is to be approved. If the reader uses another language than `writing.language`, the
  agent SHALL add a translation of the summary (`STV-026`), unless the reader asked for the original language.
- **STV-047** Where the environment of the agent offers private pages on which the reader can comment, the
  agent SHOULD hand over the page there, and SHALL answer each comment with a change or a reason. It SHALL do
  so only if that service may receive the class of the repository (`SDC-026`), and access SHALL be limited to
  the people who may read the repository. If that service adds its own scripts to a page, for comments for example,
  the agent SHALL make the page with `--hosted` (`STV-081`). Without such a service it SHALL hand over the file.
- **STV-015** The request SHALL name the fingerprint of each version. The agent SHALL record the approval
  together with these fingerprints in the pull request; the person need not repeat them. If the content of a
  version changes afterwards, other than its `status` and `FREEZE.sha256`, the agent SHALL make a new page and
  ask again. After the freeze it SHALL compare the fingerprint with the SHA-256 of `FREEZE.sha256`.
- **STV-080** If the reader hands back choices that differ from the proposal, this SHALL NOT count as an approval of the
  version. The agent SHALL change the version so that the choices are its new proposal, check it again under
  `STV-012`, and ask again with a new page (`STV-015`). A choice that contradicts a requirement SHALL be named to the
  reader before the change. If the reader approves without choices, or with unchanged ones, the proposal is approved.
- **STV-016** A person SHALL be able to approve in any words, also without having opened the page. The page
  SHALL NOT replace or change the approval rules of the Git standard.

## Command

- **STV-017** `spec-page <slug>@v<N>...` SHALL print `output.page` for the named versions, in the order given,
  in both modes. Both drafts and frozen versions SHALL be possible.
- **STV-081** With `--hosted` the page SHALL be the same except for its Content Security Policy, which then is
  `policy.hosted`: it still forbids that a frame opens an address, embedded objects, another base address, and
  sending a form, and leaves everything else, scripts and connections above all, to the policy of the page service. The policy inside the frame of a prototype SHALL stay as it is.
- **STV-018** The command SHALL write no file. It SHALL print UTF-8 with `\n` as line end on every platform.
  The same files and arguments SHALL give the same bytes (`STA-004`).
- **STV-019** The command SHALL read the work tree. If a named version does not exist, it SHALL report
  `page.unknown`. If a required file is missing or cannot be read, or a new version has an error of `STV-032`,
  it SHALL report the finding of `check-specs`. In these cases it SHALL print no page.
- **STV-038** A frozen version without answers SHALL still give a page, made from what it has: the parts that are
  always there, a part for each kind of diagram it lists, and the contract. The part `look` then shows the images
  of its summary, and `decide` its table `To approve`. Where something is missing, the page SHALL show
  `notice.earlier`, and an image that cannot be shown SHALL appear as its text alternative. A diagram in Mermaid
  or Structurizr DSL SHALL be shown as the image that the version holds, else as its source. If the rulebook has
  changed since a version was frozen, its answers to questions that still exist SHALL decide; a question it does
  not answer SHALL be listed as `not asked`, and an answer to a question that no longer exists with its `id`.
- **STV-020** At the start of the contract of each version the page SHALL show the slug, version, kind, status,
  `supersedes`, `basis`, roadmap items, and the **fingerprint**: the SHA-256 of the `FREEZE.sha256` that a freeze
  of this content would write, with the `status` line of `SPEC.toml` read as `status = "frozen"`, as 64 lowercase
  hexadecimal digits. One sentence SHALL say what the fingerprint is for.

## Page

- **STV-021** The page SHALL have the areas of `output.page` in their order: header, essentials, details,
  contract, end. Only the header SHALL come before the essentials. The parts SHALL stand in the order of the rulebook
  and carry its names as headings, numbered through essentials and details. A part SHALL appear once; if several
  versions are named, its content SHALL be grouped by version in the order given, each group headed by the kind
  and `<slug>@v<N>`.
- **STV-066** The header SHALL show the title and `In short` of the first version, the `In short` of each
  further one under its title, and the part `figures`, if it is there. It SHALL say for a draft that nothing is
  approved yet.
- **STV-044** The part `risks` SHALL show at most five risks, highest level first, then in the order of the
  versions and their tables; if there are more, all of them SHALL stand in a fold below. One sentence SHALL name
  the number of risks per level, and another the number of open points, both counted by the command. A level
  SHALL be readable without its color.
- **STV-067** The last part of the details SHALL list every question of the rulebook with the answer of each
  version, the reason if there is one, and the parts that follow from it, so that the reader sees what the page
  leaves out. In a version that is not frozen, a question of `rulebook.optional` without an answer SHALL be listed as
  `not answered`.
- **STV-023** For `N > 1` the details SHALL hold the part `wording`: the requirements that were added, changed,
  or removed against `v<N-1>`, found by comparing the two `requirements.md` in the format `requirement`, each with
  its old and new text, changed words marked by more than color, and the list of the changed files; below, folded,
  `CHANGES.md`. An ID that differs but does not occur in `CHANGES.md` SHALL be marked with `notice.unlisted`. An
  ID inside a range (`<ID>` to `<ID>`) counts as named.
- **STV-024** The contract of each version SHALL begin and end with a visible mark that says so, and
  `notice.approval` SHALL say what the approval covers. It SHALL hold, in this order: the data of `STV-020`,
  `The contract in prose`, `Promises`, the requirements with one numbered section for each section of
  `requirements.md`, the journeys, the interface catalog, the file `values.toml` if there is one, with `notice.values-unused` if the part `tuner` is not there, the program of a prototype as text, folded, and
  `overview.md`. Together with the parts this SHALL
  be the whole text of the version; nothing SHALL be left out.
- **STV-068** A citation of a requirement on the page SHALL link to its definition where the page holds it. Each
  part, version, section of the contract, and requirement SHALL have a stable `id`, so that a link or a comment
  can point to it.
- **STV-045** The page SHALL have a table of contents with one group for each group of `output.contents`, each
  with its own heading and never broken over two columns. From 1,080 CSS pixels upwards it SHALL stay visible
  beside the text while the reader scrolls; below that it SHALL stand under the header with one column per group,
  below 640 with two. Text lines SHALL hold at most 80 characters.
- **STV-049** The page SHALL show these as tables with one row per entry; the source files keep their form:
  1. the requirements, with the columns ID, Requirement, and Proof. The proof comes from `Verification`, a
     cited journey with its title; several rows for one requirement stand in one cell; without a row the cell
     reads `not stated`;
  2. the part `wording`, with the columns ID, Before, and Now, grouped under `Changed`, `Added`, and
     `Removed`; the groups `Added` and `Removed` have the columns ID and Requirement only; `notice.unlisted`
     stands under the ID;
  3. the interface catalog, as `output.catalog` defines;
  4. the numbered steps of the journeys, with the columns Step and What happens; a step has the ID of its
     journey and its number, as in `V1.3`;
  5. every other list whose items all begin with bold text, with the columns Topic and Content.

  Where one list holds requirements and other items that begin with bold text, each unbroken run of one sort
  is a table of its own, in the order of the source. Other text stays where it is.
- **STV-052** In a table of the page, columns that are compared with each other, such as before and after,
  SHALL have the same width. The heading of a group of rows SHALL differ from the first column by a background
  of its own, not by weight or color of the text alone.
- **STV-050** Below 640 CSS pixels each table row SHALL become a block in which each cell after the first
  carries the name of its column, so that no table needs scrolling sideways because of its columns.
- **STV-051** The page SHALL fold only what `output.page` marks as folded or a requirement of this file names as
  folded, with the HTML element `details` and a label that names the content. The definitions of the
  requirements and the parts of the essentials SHALL NOT stand in a fold. Print SHALL show folded text.
- **STV-022** Each view SHALL be shown in the part of its kind with title, picture, caption, and text
  alternative, and an entry `none` with its reason. Alternatives SHALL stand apart and be marked as not chosen. A
  view that no part shows SHALL stand in the contract.
- **STV-025** With `--findings <file>` the page SHALL show this Markdown file as the part `review`. Without it,
  the header SHALL say `notice.no-findings`.
- **STV-026** With `--translation <slug>@v<N>:<language>=<file>` the page SHALL show the translated sections of
  the summary in place of the originals, marked with `notice.translation`. `Promises` and `The contract in prose`
  SHALL stand in the contract in the original, and their translation directly before its beginning; the original
  `summary.md` SHALL stand, folded, at the end of the contract. A translation SHALL have a title and the same number
  of level-2 sections as the original in the same order, with headings of its own language, the same images, and in
  each table the same number of rows and columns, no empty cell, and the same citations. The words that a format fixes, such as
  `Starts: on` or a column of the board, and the keys of switches SHALL stay as in the original; texts of
  `values.toml` SHALL appear in the original language. Otherwise, or if the
  version has no summary, the command SHALL report `page.translation`.
- **STV-027** The page SHALL show Markdown of the subset `markdown`. Everything else, HTML included, SHALL
  appear as plain text, never be left out.
- **STV-028** The page SHALL meet *WCAG 2.2 AA*, have a light and a dark appearance, be usable from 320 CSS
  pixels upwards, and be printable in full, in the current versions of Chrome, Firefox, and Safari. Wide
  code, drawings, and images SHALL scroll inside their own area. Headings and notices of the page SHALL be
  English, except for translated sections; text of a version SHALL carry `writing.language` as its `lang`, and a
  translation its own.
- **STV-029** The page SHALL be one file that loads nothing: styles, images, typefaces, its script, and prototypes are
  embedded.
- **STV-030** A page without an operated part SHALL contain no script. Any other page SHALL contain exactly one, the
  script of the tool. It SHALL be the same on every page, hold no text of a version, take what it needs from the
  elements of the page, and write text only as text. The Content Security Policy SHALL allow only the own style
  sheets and scripts of the page and of its prototypes, by hash, and embedded images and typefaces (`policy.file`).
- **STV-074** A prototype SHALL run only in a frame that `prototype.frame` defines: with an origin of its own, without
  access to the page or to storage, without windows, dialogs, or forms, and with its own Content Security Policy inside
  the frame. It SHALL NOT be able to load a file, to send a request, to open a data channel, or to write to the
  clipboard by itself, except for what *STRIDE* names as still possible; the page SHALL say both with `prototype.frame.notice`.

## Checks

- **STV-031** `check-specs` SHALL report an error for each finding of `STV-032` in a new version. A version
  that is frozen, or with `--base` frozen at the base, SHALL get no finding of this feature (`SPL-046`).
- **STV-032** Errors SHALL be what the messages `specs.*` of `interfaces.toml` name: `specs.answers`,
  `specs.summary`, `specs.promise`, `specs.sections`, `specs.steps`, `specs.verification`, `specs.views`,
  `specs.view-file`, `specs.drawing`, `specs.values`, and `specs.prototype`. What a requirement asks beyond that, such as whether a picture of the
  state before is needed (`STV-010`), is the work of the reviewer (`STV-012`).
- **STV-033** Warnings SHALL be: `specs.summary-long` above a limit of `limits`. Warnings SHALL NOT change the
  exit status.
- **STV-034** The checks SHALL NOT judge whether a text is easy to read, an answer is right, or a view shows the
  truth. That is the work of the reviewer (`STV-012`).

## Rules in the standards

- **STV-035** The bundle SHALL state these rules once, with their owner: `STV-001` to `STV-011`, `STV-039` to
  `STV-043`, `STV-053` to `STV-062`, `STV-072`, `STV-073`, and `STV-075` to `STV-077` in the specification layout standard;
  `STV-012` to `STV-016`, `STV-047`, and `STV-080` in the spec-driven development cycle; `STV-063` to `STV-065` and `STV-070` in the user-interface standard; and the
  formats of the drawings in the diagram rules of the architecture standard. `SPL-020`, `SPL-021`, `SPL-036`,
  `SPL-042`, `SPL-052` to `SPL-057`, `SPL-059`, `SPL-062` to `SPL-064`, `SDD-002`, `SDD-017`, `SDD-020`, `ARC-046`,
  `ARC-051`, `ARC-052`, and `ARC-055` SHALL be adapted to them. `ARC-051` SHALL allow drawings as a third notation
  inside `docs/specs/`; the sources that `ARC-055` asks for stand in the field `source` of a drawing. A `flow` view is a flowchart of steps
  and decisions, the way of a failure included. A `network` view shows zones, hosts or services, and for each
  connection its direction, protocol, and port, and whether it crosses a trust boundary. Diagrams outside
  `docs/specs/` SHALL stay Mermaid or Structurizr DSL (`ARC-051`). No new skill SHALL be added.

## Quality

- **STV-046** Performance efficiency: for five versions with 100 requirements each, `spec-page` SHALL finish
  within 10 seconds on a computer that is at most five years old.
- **STV-048** Usability: a reader who does not know the contract SHALL be able to say after three minutes with
  the page what it is about, what changes, and what is to be approved. Before the first release with this
  feature, two people who do not know the contract SHALL try this, and both SHALL name all three correctly.
  Otherwise the page or the summary is changed and the trial repeated. The result SHALL stand in the
  development note of RM-47.

## Security and data

- **Surfaces and trust boundaries:** new inputs are the values and the program of a prototype; answers, drawings, and
  the theme are known from version 2. The frame is a new trust boundary: inside it runs code of the version. Like the other files of the repository, the findings, and the translation they are untrusted text; the page is
  opened in a browser, which is the trust boundary. *STRIDE* model: `standards-architecture@v13`.
- **STV-036** The command SHALL escape all text of files and arguments for its place in the HTML, in the SVG of a
  drawing included. It SHALL embed images and logos only as `data:` URIs of `img` elements, so that no script in
  an SVG runs and nothing external loads. The program of a prototype SHALL stand in the page only as escaped text; the
  script of the tool hands it to the frame. It SHALL turn only `https:` links and links within the page into links.
- **STV-069** The command SHALL write a value of a theme into the style sheet only if the whole value, without a
  line break, matches the pattern of its field in the format `theme`; names of typefaces SHALL be written as
  quoted strings. So no value can add a rule, a selector, or an address. The name and the text alternative of a
  theme go only into the HTML and are escaped (`STV-036`).
- **STV-037** The command SHALL read only regular files inside the repository, and the files of `--findings`
  and `--translation`, which MAY lie elsewhere because the caller names them. It SHALL refuse a view or a file of
  a theme whose path is absolute, contains `..`, is a link, or leaves its place: the version for a view and `values.toml`, the
  directory of the theme for a typeface or a logo. The limits of `limits` for the size of files and of drawings
  SHALL apply.
- **STRIDE:** spoofing: a page can be forged, so the approval names the fingerprint, which anyone can compute
  again (`STV-015`). Tampering: the command writes nothing; a theme holds only values of a fixed form and must
  keep the contrast (`STV-065`, `STV-069`). Residual risk: a prepared typeface can show other letters than the text
  has, and a logo can carry a text. So the page names the theme with its digest (`STV-070`), and a change of a theme
  is reviewed (`STV-012`). Repudiation: the approval with its
  fingerprint stands in the pull request. Information disclosure: the page repeats the content of the version and
  goes only where the repository content may go; a wrong no is shown with its question (`STV-067`). Denial of
  service: limits of `STV-037`. Elevation of privilege: outside the frame no content of a version is run (`STV-030`, `STV-036`, `STA-053`);
  inside it the program of a prototype runs only after *Start* and only with what `STV-074` leaves it. Residual risks: in
  Firefox and in the engine of Safari it can still make the browser look up a name or open an empty connection to an
  address, and in the engine of Safari also send a report on a policy that the program adds itself. It can hide in that
  address what the reader has set, but nothing of the page, which it cannot read. No policy of a page that was tried
  prevents this. When the reader copies something inside the frame, it can change what is copied. A
  prototype can show misleading text inside its frame, and one with an endless loop can stop the page until it is
  closed. So the reviewer reads the program (`STV-012`) and looks for addresses in it. With `--hosted` the page
  service decides which scripts run; escaping (`STV-036`) is then the only protection of the page outside the frame.
- **Data:** the command and the page store and send nothing; choices are gone when the page is closed. Under `STV-047` the agent stores the page with a page
  service; the class limit of `SDC-026` applies, and the agent deletes the page there when the version is
  frozen or dropped. Apart from that, the page has the class of the repository (`repository.classification`).
  A page that is no longer needed is deleted by whoever saved it.
- **Secrets, authentication, authorization:** none; the approval stays a control of the git host.
- **Cryptography:** SHA-256 for the fingerprint and the hash of the style sheets and scripts (`SDC-018`, hashing row).
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no connection); `SEC-` rules on sessions and CORS (no
  server); `OPS-` rules (no deployed instance).
