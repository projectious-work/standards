# standards-contract-review: requirements (feature, v1)

Normative, *EARS* style. IDs `STV-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v9` (`STA-NNN`). Terms of the basis apply. Additional terms: **version** = a
directory `docs/specs/<slug>/v<N>/`; **view** = a diagram or a screen design; **reader** = the person who is
asked to approve; **page** = the output of `spec-page`; **new version** = a draft, or with `--base` a version
that is not frozen at the base. `interfaces.toml` holds the formats, the required views, the limits, the
output, and the messages; this file cites their `id`s.

## Summary

- **STV-001** Every version SHALL contain `summary.md` in the format `summary`: a level-1 title and the five
  level-2 sections of the format, in its order, none empty.
- **STV-002** The first four sections SHALL be written for a reader who does not know the code. They SHALL
  explain each technical term they cannot avoid, and they SHALL contain no rule ID or requirement ID except
  the citations of `STV-004`. An image shown there SHALL suit the same reader and show no ID; the sources of
  a diagram (`ARC-055`) then stand in comments of its file.
- **STV-003** `What changes` SHALL compare the state before with the state after; in a `v1` that means the
  situation without the specification. `To approve` SHALL name every breaking change, cost, accepted risk,
  and rejected main alternative that the version adds, and every decision that is still open. If there is
  none, it SHALL say so.
- **STV-004** `Promises` SHALL list what the user of the result can rely on, as one list with one promise per
  item and at least one item. Each item SHALL cite in parentheses at least one requirement that
  `requirements.md` of the version defines (format `requirement`).
- **STV-005** `summary.md` SHALL be non-normative. Where it contradicts `requirements.md` or the interface
  catalog, those SHALL apply, and the contradiction SHALL be a finding that blocks the freeze.

## Views

- **STV-006** `SPEC.toml` of every version SHALL list its views as `[[view]]` tables in the format `view`.
  For each view kind that `required_views` names for the kind of the version, it SHALL hold at least one
  view that is not an alternative, or exactly one entry with `none` and the reason.
- **STV-007** A view SHALL have a title and a text alternative (`alt`). Its `file` SHALL be the source: Mermaid
  or Structurizr DSL for a diagram, an image or a text capture for a screen.
- **STV-008** A diagram SHOULD have an `image`, an SVG drawn from its source, together with `source_sha256`,
  the SHA-256 of the source it was drawn from. A screen in SVG, PNG, JPEG, WebP, or text SHALL be its own
  image.
- **STV-009** If a `feature` version changes what a person sees, it SHALL contain screen designs of each new
  or changed view, terminal output included. A `none` entry for `screen` SHALL be allowed only where no
  person sees the result.
- **STV-010** The first four sections of `summary.md` SHALL show one to three views of the version as Markdown
  images, `![<alt>](<image>)`, each the image of a listed view that is not an alternative. If the version
  has screen designs in an image format, at least one of them SHALL be among these. A version in which no
  view has an image SHALL need none.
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
- **STV-015** The request SHALL name the fingerprint of each version. The agent SHALL record the approval
  together with these fingerprints in the pull request; the person need not repeat them. If the content of a
  version changes afterwards, other than its `status` and `FREEZE.sha256`, the agent SHALL make a new page
  and ask again. After the freeze it SHALL compare the fingerprint with the SHA-256 of `FREEZE.sha256`.
- **STV-016** A person SHALL be able to approve in any words, also without having opened the page. The page
  SHALL NOT replace or change the approval rules of the Git standard.

## Command

- **STV-017** `spec-page <slug>@v<N>...` SHALL print `output.page` for the named versions, in the order given,
  in both modes. Both drafts and frozen versions SHALL be possible.
- **STV-018** The command SHALL write no file. It SHALL print UTF-8 with `\n` as line end on every platform.
  The same files and arguments SHALL give the same bytes (`STA-004`).
- **STV-019** The command SHALL read the work tree. If a named version does not exist, it SHALL report
  `page.unknown`. If a required file is missing or cannot be read, or a new version has an error of
  `STV-032`, it SHALL report the finding of `check-specs`. In these cases it SHALL print no page.
- **STV-038** For a frozen version without `summary.md`, `<slug>@v<N>` SHALL stand in place of the title, the
  part `summary` SHALL show `notice.no-summary`, and the part `prose` SHALL leave the version out. Without
  `[[view]]`, the part `views` SHALL show `notice.no-views`. A frozen version that has errors of `STV-032`
  SHALL still give a page; an image that cannot be shown SHALL appear as its text alternative.
- **STV-020** For each version the page SHALL show the slug, version, kind, status, `supersedes`, `basis`,
  roadmap items, and the **fingerprint**: the SHA-256 of the `FREEZE.sha256` that a freeze of this content
  would write, with the `status` line of `SPEC.toml` read as `status = "frozen"`, as 64 lowercase
  hexadecimal digits.

## Page

- **STV-021** The page SHALL have the parts of `output.page` in their order. The part `summary` of all versions
  SHALL come before any other part of any version. It SHALL show the first four sections of `summary.md`
  with their images, and `To approve` SHALL stand out visually.
- **STV-022** The part `views` SHALL show each view with title, image, and text alternative, and each `none`
  entry with its reason. Alternatives SHALL stand apart and be marked as not chosen. A diagram without a
  current image SHALL show its source and `notice.no-image`.
- **STV-023** For `N > 1` the part `changes` SHALL show the requirements that were added, changed, or removed
  against `v<N-1>`, found by comparing the two `requirements.md` in the format `requirement`, each with its
  old and new text. It SHALL list each changed file, and it SHALL show `CHANGES.md` below. An ID that differs
  but does not occur in `CHANGES.md` SHALL be marked with `notice.unlisted`.
- **STV-024** The part `contract` SHALL hold `requirements.md`, `journeys.md`, the interface catalog, and
  `overview.md` in full. No part of the page SHALL be folded, so that links, search, and print reach
  everything. A citation of a requirement on the page SHALL link to its definition where the page holds it.
- **STV-025** With `--findings <file>` the page SHALL show this Markdown file as the part `findings`. Without
  it, the part SHALL say `notice.no-findings`.
- **STV-026** With `--translation <slug>@v<N>:<language>=<file>` the page SHALL show the translated summary in
  place of the original in the parts `summary` and `prose`, marked with `notice.translation`, and the
  original at the start of the part `contract`. A translation SHALL have a title and five level-2 sections in
  the order of the format, with headings of its own language, the same images, and the same number of
  promises with the same citations. Otherwise, or if the version has no summary, the command SHALL report
  `page.translation`.
- **STV-027** The page SHALL show Markdown of the subset `markdown`. Everything else, HTML included, SHALL
  appear as plain text, never be left out.
- **STV-028** The page SHALL meet *WCAG 2.2 AA*, have a light and a dark appearance, be usable from 320 CSS
  pixels upwards, and be printable in full, in the current versions of Chrome, Firefox, and Safari. Wide
  tables, code, and images SHALL scroll inside their own area. Headings and notices of the page SHALL be
  English; text of a version SHALL carry `writing.language` as its `lang`, and a translation its own.
- **STV-029** The page SHALL be one file that loads nothing: styles and images are embedded.
- **STV-030** The page SHALL contain no script. Its Content Security Policy SHALL allow only its own style
  sheet, by hash, and embedded images.

## Checks

- **STV-031** `check-specs` SHALL report an error for each finding of `STV-032` in a new version. A version that
  is frozen, or with `--base` frozen at the base, SHALL get no finding of this feature (`SPL-046`).
- **STV-032** Errors SHALL be: `specs.summary` (`STV-001`, `STV-010`), `specs.promise` (`STV-004`),
  `specs.views` (`STV-006`), and `specs.view-file` for an entry that breaks the format `view`, a file that is
  missing or not allowed (`STV-037`), or a `source_sha256` that does not match the source.
- **STV-033** Warnings SHALL be: `specs.summary-long` above a limit of `limits`, and `specs.view-image` for a
  diagram without `image`. Warnings SHALL NOT change the exit status.
- **STV-034** The checks SHALL NOT judge whether a text is easy to read or a view is right. That is the work of
  the reviewer (`STV-012`).

## Rules in the standards

- **STV-035** The bundle SHALL state these rules once, with their owner: `STV-001` to `STV-011` in the
  specification layout standard, with the table of required views; `STV-012` to `STV-016` in the spec-driven
  development cycle; and the view kinds `flow` and `network` in the diagram rules of the architecture
  standard. A `flow` view is a flowchart of steps and decisions. A `network` view shows zones, hosts or
  services, and for each connection its direction, protocol, and port, and whether it crosses a trust
  boundary. `SPL-020`, `SPL-021`, `SPL-036`, `SPL-042`, `SDD-002`, `ARC-051`, and `ARC-052` SHALL be adapted
  to them. No new skill SHALL be added.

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
- **Data:** none stored or sent; the page has the class of the repository (`repository.classification`). A page
  that is no longer needed is deleted by whoever saved it.
- **Secrets, authentication, authorization:** none; the approval stays a control of the git host.
- **Cryptography:** SHA-256 for the fingerprint, `source_sha256`, and the hash of the style sheet (`SDC-018`,
  hashing row).
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no connection); `SEC-` rules on sessions and CORS (no
  server); `OPS-` rules (no deployed instance).
