# standards-contract-review: requirements (feature, v1)

Normative, *EARS* style. IDs `STV-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v9` (`STA-NNN`). Terms of the basis apply. Additional terms: **version** = a directory
`docs/specs/<slug>/v<N>/`; **view** = a diagram or a screen design; **reader** = the person who is asked to
approve; **page** = the output of `spec-page`; **new version** = a draft, or with `--base` a version that is
not frozen at the base. `interfaces.toml` holds the formats, the required sections and views, the limits, the
output, and the messages; this file cites their `id`s.

## Summary

- **STV-001** Every version SHALL contain `summary.md` in the format `summary`: a level-1 title and the five
  level-2 sections of the format, in its order, none empty.
- **STV-002** The first four sections SHALL be written for a reader who does not know the code. They SHALL
  explain each technical term they cannot avoid, and they SHALL contain no rule ID or requirement ID except
  the citations of `STV-004`. An image shown there SHALL suit the same reader and show no ID of the
  repository; invented IDs of an example in a mockup are allowed; the sources of a diagram (`ARC-055`) then
  stand in comments of its file.
- **STV-003** `What changes` SHALL be a table that compares the state before with the state after, one row per
  topic; in a `v1`, before means the situation without the specification. `To approve` SHALL name every
  breaking change, cost, accepted risk, and rejected main alternative that the version adds, and every
  decision that is still open. `To approve` SHALL be a table with one row per point; if there is none, one row
  SHALL say so.
- **STV-004** `Promises` SHALL be a table of what the user of the result can rely on, with one promise per row
  and at least one row. Each row SHALL cite at least one requirement that `requirements.md` of the version
  defines (format `requirement`).
- **STV-005** `summary.md` SHALL be non-normative. Where it contradicts `requirements.md` or the interface
  catalog, those SHALL apply, and the contradiction SHALL be a finding that blocks the freeze.

## Required sections

- **STV-039** Every version SHALL contain the sections of the format `sections`, each with content. A section
  that does not apply SHALL say so and why in one sentence. Further sections MAY stand beside them. For
  `Risks`, `Open points`, and `Verification` the rules of `STV-041` and `STV-042` apply instead. Names of
  sections and columns, levels, methods, and the word `None` SHALL be English in every `writing.language`.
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

## Views

- **STV-006** `SPEC.toml` of every version SHALL list its views as `[[view]]` tables in the format `view`. For
  each view kind that `required_views` names for the kind of the version, it SHALL hold at least one view that
  is not an alternative, or exactly one entry with `none` and the reason.
- **STV-007** A view SHALL have a title and a text alternative (`alt`). Its `file` SHALL be the source:
  Mermaid or Structurizr DSL for a diagram, an image or a text capture for a screen.
- **STV-008** A diagram SHOULD have an `image`, an SVG drawn from its source, together with `source_sha256`,
  the SHA-256 of the source it was drawn from. A screen in SVG, PNG, JPEG, or WebP SHALL be its own image. A
  text capture has no image; the page SHALL show it as preformatted text.
- **STV-009** If a `feature` version changes what a person sees, it SHALL contain screen designs of each new
  or changed view, terminal output included. A `none` entry for `screen` SHALL be allowed only where no person
  sees the result.
- **STV-010** The first four sections of `summary.md` SHALL show one to three views of the version as Markdown
  images, `![<alt>](<image>)`, each the image of a listed view that is not an alternative. If the version has
  screen designs in an image format, at least one of them SHALL be among these. A version in which no view has
  an image SHALL need none. A text capture does not count as an image here.
- **STV-011** An alternative that was not chosen (`SDD-013`) SHALL have `alternative = true`. Screen designs
  SHALL show invented data only.

## Review

- **STV-012** Before a person is asked to approve a new version, a reviewer under the rules of `SDD-026` to
  `SDD-028` SHALL compare the summary and the views with the contract: every promise is kept by the
  requirements it cites, `To approve` is complete (`STV-003`), and nothing in the summary goes beyond the
  contract. On the small-change path (`SDD-002`) the author SHALL do this comparison.
- **STV-013** When an agent asks a person to review or approve one or more versions, it SHALL hand over one
  page made by `spec-page` from a work tree in which these versions are committed and unchanged. This SHALL
  include the small-change path, where the page accompanies the request to merge.
- **STV-014** The message with the page SHALL say in the language of the reader what the contract is about,
  what changes, and what is to be approved. If the reader uses another language than `writing.language`, the
  agent SHALL add a translation of the summary (`STV-026`).
- **STV-047** Where the environment of the agent offers private pages on which the reader can comment, the
  agent SHOULD hand over the page there, and SHALL answer each comment with a change or a reason. It SHALL do
  so only if that service may receive the class of the repository (`SDC-026`), and access SHALL be limited to
  the people who may read the repository. Otherwise it SHALL hand over the file.
- **STV-015** The request SHALL name the fingerprint of each version. The agent SHALL record the approval
  together with these fingerprints in the pull request; the person need not repeat them. If the content of a
  version changes afterwards, other than its `status` and `FREEZE.sha256`, the agent SHALL make a new page and
  ask again. After the freeze it SHALL compare the fingerprint with the SHA-256 of `FREEZE.sha256`.
- **STV-016** A person SHALL be able to approve in any words, also without having opened the page. The page
  SHALL NOT replace or change the approval rules of the Git standard.

## Command

- **STV-017** `spec-page <slug>@v<N>...` SHALL print `output.page` for the named versions, in the order given,
  in both modes. Both drafts and frozen versions SHALL be possible.
- **STV-018** The command SHALL write no file. It SHALL print UTF-8 with `\n` as line end on every platform.
  The same files and arguments SHALL give the same bytes (`STA-004`).
- **STV-019** The command SHALL read the work tree. If a named version does not exist, it SHALL report
  `page.unknown`. If a required file is missing or cannot be read, or a new version has an error of `STV-032`,
  it SHALL report the finding of `check-specs`. In these cases it SHALL print no page.
- **STV-038** For a frozen version without `summary.md`, `<slug>@v<N>` SHALL stand in place of the title, the
  part `summary` SHALL show `notice.no-summary`, and the part `prose` SHALL leave the version out. Without
  `[[view]]`, the part `views` SHALL show `notice.no-views`. A frozen version that has errors of `STV-032`
  SHALL still give a page; an image that cannot be shown SHALL appear as its text alternative. Where such a
  version has no table in the format `risks`, `open-points`, or `verification`, the parts `risks` and `tests`
  SHALL show `notice.no-table` for it.
- **STV-020** For each version the page SHALL show the slug, version, kind, status, `supersedes`, `basis`,
  roadmap items, and the **fingerprint**: the SHA-256 of the `FREEZE.sha256` that a freeze of this content
  would write, with the `status` line of `SPEC.toml` read as `status = "frozen"`, as 64 lowercase hexadecimal
  digits.

## Page

- **STV-021** The page SHALL have the parts of `output.page` in their order, and each named version SHALL have
  its place in the part, in the order given. The part `summary` SHALL be one summary for all versions, in this
  order: `In short` of the first version; `What changes` as one table; the images of the summaries, each as a
  link to its view in the part `views`; `To approve` as one table that stands out visually; `Promises` as one
  table; and a table of the versions with the fields of `STV-020` and, except for the first, their `In short`.
  In the three tables the rows SHALL be grouped by version, each group headed by the kind and `<slug>@v<N>`,
  also when only one version is named. Only the header SHALL come earlier. Headings and column names in this
  part SHALL be those of the format `summary`; if every named version has a translation into the same
  language, they SHALL be those of the translation of the first version. A translated text SHALL carry its
  language as `lang`, and `notice.translation` SHALL stand beside the name of its version. The mockup leaves
  out the table of the versions and the column Version of the part `risks`.
- **STV-044** The header SHALL show `output.glance`: figures that the command counts itself, each with a link
  to its part. The part `risks` SHALL show the risks of all versions in one table with the columns Level,
  Risk, Response, and Version, highest level first, and the open points in one table with their columns and
  Version. The part `tests` SHALL show the table `Verification` and the journeys. A level SHALL be readable
  without its color. Risks of one level SHALL stand in the order of the versions and then of their tables,
  each with its version. A requirement has a proof if a row of `Verification` names it. In a `v1` every
  requirement counts as new.
- **STV-045** From 1,100 CSS pixels upwards the links to the parts SHALL stay visible beside the text while
  the reader scrolls; below that they SHALL stand under the header. Text lines SHALL hold at most 80
  characters. In the old and the new text of a requirement, changed words SHALL be marked by more than color.
- **STV-049** The page SHALL show these as tables with one row per entry; the source files keep their form:
  1. the requirements, with the columns ID, Requirement, and Proof. The proof comes from `Verification`, a
     cited journey with its title; several rows for one requirement stand in one cell; without a row the cell
     reads `not stated`;
  2. the part `changes`, with the columns ID, Before, and Now, grouped under `Changed`, `Added`, and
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
- **STV-051** The page SHALL fold only what `output.page` marks as folded, with the HTML element `details` and
  a label that names the content. The definitions of the requirements, the rows of `changes`, and the parts
  `summary`, `risks`, and `findings` SHALL NOT stand in a fold; a folded source file MAY repeat a risk or an
  open point that the part `risks` shows. Print SHALL show folded text.
- **STV-022** The part `views` SHALL show each view with title, image, and text alternative, and each `none`
  entry with its reason. Alternatives SHALL stand apart and be marked as not chosen. A diagram without a
  current image SHALL show its source and `notice.no-image`. This notice is for diagrams only.
- **STV-023** For `N > 1` the part `changes` SHALL show the requirements that were added, changed, or removed
  against `v<N-1>`, found by comparing the two `requirements.md` in the format `requirement`, each with its
  old and new text. It SHALL list each changed file, and it SHALL show `CHANGES.md` below. An ID that differs
  but does not occur in `CHANGES.md` SHALL be marked with `notice.unlisted`. An ID inside a range (`<ID>` to
  `<ID>`) counts as named.
- **STV-024** The part `contract` SHALL hold `requirements.md`, the interface catalog, `overview.md`, and
  `summary.md` in full. A citation of a requirement on the page SHALL link to its definition where the page
  holds it. Each part, version, and requirement SHALL have a stable `id`, so that a link or a comment can
  point to it.
- **STV-025** With `--findings <file>` the page SHALL show this Markdown file as the part `findings`. Without
  it, the part SHALL say `notice.no-findings`.
- **STV-026** With `--translation <slug>@v<N>:<language>=<file>` the page SHALL show the translated summary in
  place of the original in the parts `summary` and `prose`, marked with `notice.translation`, and the original
  at the start of the part `contract`. A translation SHALL have a title and five level-2 sections in the order
  of the format, with headings of its own language, the same images, and in each table the same number of rows
  and columns, no empty cell, and the same citations. Otherwise, or if the version has no summary, the command
  SHALL report `page.translation`.
- **STV-027** The page SHALL show Markdown of the subset `markdown`. Everything else, HTML included, SHALL
  appear as plain text, never be left out.
- **STV-028** The page SHALL meet *WCAG 2.2 AA*, have a light and a dark appearance, be usable from 320 CSS
  pixels upwards, and be printable in full, in the current versions of Chrome, Firefox, and Safari. Wide
  tables, code, and images SHALL scroll inside their own area. Headings and notices of the page SHALL be
  English, except as `STV-021` says for translations; text of a version SHALL carry `writing.language` as its
  `lang`, and a translation its own.
- **STV-029** The page SHALL be one file that loads nothing: styles and images are embedded.
- **STV-030** The page SHALL contain no script. Its Content Security Policy SHALL allow only its own style
  sheet, by hash, and embedded images.

## Checks

- **STV-031** `check-specs` SHALL report an error for each finding of `STV-032` in a new version. A version
  that is frozen, or with `--base` frozen at the base, SHALL get no finding of this feature (`SPL-046`).
- **STV-032** Errors SHALL be: `specs.summary` (`STV-001`, `STV-003`, `STV-010`, and in `Promises` a missing
  table or an empty cell in the column `Promise`), `specs.promise` (`STV-004` otherwise: no row, no citation,
  or an unknown ID), `specs.sections` (`STV-039`, `STV-041`), `specs.verification` (`STV-042`), `specs.views`
  (`STV-006`), and `specs.view-file` for an entry that breaks the format `view`, a file that is missing or not
  allowed (`STV-037`), or a `source_sha256` that does not match the source.
- **STV-033** Warnings SHALL be: `specs.summary-long` above a limit of `limits`, and `specs.view-image` for a
  diagram without `image`. Warnings SHALL NOT change the exit status.
- **STV-034** The checks SHALL NOT judge whether a text is easy to read or a view is right. That is the work
  of the reviewer (`STV-012`).

## Rules in the standards

- **STV-035** The bundle SHALL state these rules once, with their owner: `STV-001` to `STV-011` and `STV-039`
  to `STV-043` in the specification layout standard, with the table of required views; `STV-012` to `STV-016`
  and `STV-047` in the spec-driven development cycle; and the view kinds `flow` and `network` in the diagram
  rules of the architecture standard. A `flow` view is a flowchart of steps and decisions. A `network` view
  shows zones, hosts or services, and for each connection its direction, protocol, and port, and whether it
  crosses a trust boundary. `SPL-020`, `SPL-021`, `SPL-036`, `SPL-042`, `SDD-002`, `SDD-017`, `SDD-020`,
  `ARC-046`, `ARC-051`, `ARC-052`, and `ARC-055` SHALL be adapted to them. No new skill SHALL be added.

## Quality

- **STV-046** Performance efficiency: for five versions with 100 requirements each, `spec-page` SHALL finish
  within 10 seconds on a computer that is at most five years old.
- **STV-048** Usability: a reader who does not know the contract SHALL be able to say after three minutes with
  the page what it is about, what changes, and what is to be approved. Before the first release with this
  feature, two people who do not know the contract SHALL try this, and both SHALL name all three correctly.
  Otherwise the page or the summary is changed and the trial repeated. The result SHALL stand in the
  development note of RM-47.

## Security and data

- **Surfaces and trust boundaries:** new arguments and one new output. The files of the repository, the
  findings, and the translation are untrusted text; the page is opened in a browser, which is the new trust
  boundary. *STRIDE* model: `standards-architecture@v9`.
- **STV-036** The command SHALL escape all text of files and arguments for its place in the HTML. It SHALL
  embed images only as `data:` URIs of `img` elements, so that no script in an SVG runs and nothing external
  loads. It SHALL turn only `https:` links and links within the page into links.
- **STV-037** The command SHALL read only regular files inside the repository, and the files of `--findings`
  and `--translation`, which MAY lie elsewhere because the caller names them. It SHALL refuse a view whose
  path is absolute, contains `..`, is a link, or leaves the version. A view above 1,000,000 bytes SHALL be
  reported as `specs.view-file`.
- **STRIDE:** spoofing: a page can be forged, so the approval names the fingerprint, which anyone can compute
  again (`STV-015`). Tampering: the command writes nothing. Repudiation: the approval with its fingerprint
  stands in the pull request. Information disclosure: the page repeats the content of the version and goes
  only where the repository content may go. Denial of service: size limit of `STV-037`. Elevation of
  privilege: no content is run (`STV-030`, `STV-036`, `STA-053`).
- **Data:** the command stores and sends nothing. Under `STV-047` the agent stores the page with a page
  service; the class limit of `SDC-026` applies, and the agent deletes the page there when the version is
  frozen or dropped. Apart from that, the page has the class of the repository (`repository.classification`).
  A page that is no longer needed is deleted by whoever saved it.
- **Secrets, authentication, authorization:** none; the approval stays a control of the git host.
- **Cryptography:** SHA-256 for the fingerprint, `source_sha256`, and the hash of the style sheet (`SDC-018`,
  hashing row).
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no connection); `SEC-` rules on sessions and CORS (no
  server); `OPS-` rules (no deployed instance).