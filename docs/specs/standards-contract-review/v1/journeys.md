# standards-contract-review: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`.

## V1 A person approves a change

1. An agent drafts a new version of a concept, an architecture, and a feature, and asks for approval: the
   person gets one page for all three and a message in their language (`STV-013`, `STV-014`, `STV-017`).
2. The page starts with one summary for all three: subject, changes, important screens, approval, promises,
   each table grouped by contract. No other part comes earlier (`STV-021`).
3. The person follows the citation of a promise and reaches the requirement (`STV-024`).
4. The person approves in their own words. The agent records the approval with the fingerprints of the request
   in the pull request. After the freeze, `sha256sum FREEZE.sha256` gives the same values (`STV-015`,
   `STV-020`).
5. One word of a requirement changes after the approval: the fingerprint differs, and the person is asked
   again (`STV-015`).

## V2 A draft is incomplete

1. No `summary.md`, a missing section, an empty section, or two sections in the wrong order: `check-specs`
   exits 1 `specs.summary` (`STV-001`, `STV-032`).
2. `Promises` as a list instead of a table; `To approve` with a table that has no row: `specs.summary` each
   (`STV-003`, `STV-004`, `STV-032`). A promise without a citation, or with an ID that `requirements.md` does
   not define: `specs.promise` (`STV-004`).
3. A feature without an entry for `screen`: `specs.views`. With `none` and a reason: no finding (`STV-006`).
4. Both a view and a `none` entry of one kind; a kind that has only an alternative: `specs.views` each
   (`STV-006`). No image in the summary, four images, screens but none of them shown, an alternative, or an
   image that is not listed: `specs.summary` each. With only a text capture and a diagram without an image
   there is no such finding (`STV-010`).
5. A view whose file is missing, lies outside the version, is a link, has another type, or is too large; a
   source that changed after its image was drawn: `specs.view-file` each (`STV-008`, `STV-032`, `STV-037`).
6. An overview without `Risks`; a section without text; a risk with the level `huge`; an open point without a
   date: `specs.sections` each. `None, because ...` under `Open points`: no finding (`STV-039`, `STV-041`).
7. A requirement that the table `Verification` leaves out, a method `trust`: `specs.verification` each. A
   range that includes the requirement: no finding (`STV-042`).
8. 301 words in the first four sections; a diagram without an image: a warning each, exit 0 (`STV-033`).
9. A version frozen before this feature has none of this: no finding, with and without `--base` (`STV-031`). A
   version frozen on the branch but not at the base: findings as for a draft (`STV-031`).

## V3 The page shows what really changed

1. A requirement is added, one changed, one removed: the page shows each with old and new text (`STV-023`).
2. `CHANGES.md` leaves out the changed one: the page marks it (`STV-023`).
3. A `v1`: the part says that everything is new (`STV-023`).
4. A version frozen before this feature: the page shows its name as title, the two notices, the changes, and
   the full contract, leaves out the prose, and shows `notice.no-table` for risks and tests; the header says
   for which version figures are not stated (`STV-038`).
5. The figures in the header match the contracts: 2 new requirements, 1 high risk, no open point. The high
   risk stands first (`STV-044`).
6. A requirement that is only wrapped differently does not appear as changed (`STV-023`).
7. A `none` entry appears with its reason, an alternative stands apart and is marked as not chosen, and a
   diagram without an image shows its source (`STV-022`).

## V4 Findings and translation

1. `--findings` with a Markdown file: its text appears after the summaries. Without the option, the page says
   that no findings were handed in (`STV-025`).
2. `--translation` with a German summary: the page shows it, marked and with `lang="de"`, and the original at
   the start of the full contract (`STV-026`, `STV-028`).
3. Two of three versions have a German translation: headings and column names are English, the German rows are
   marked. All three have one: headings and column names are German (`STV-021`, `STV-026`).
4. A translation with four sections or with a changed citation: exit 1 `page.translation`, no page
   (`STV-026`). The same for a version without a summary (`STV-026`).

## V5 The page is safe and usable

1. A requirement with `<script>`, a link with `javascript:`, and an SVG with a script: the text is visible,
   nothing runs, the link is plain text (`STV-027`, `STV-030`, `STV-036`).
2. Open the page without a network: it is complete, and the browser reports no request (`STV-029`).
3. View it at 320 and 1,440 pixels, light and dark, with the keyboard only, and in print: every part is
   readable, and nothing but tables, code, and images scrolls sideways (`STV-028`).
4. At 1,440 pixels the links to the parts stay visible while scrolling, and old and new text stand side by
   side. At 390 pixels each table row is a block with the column names, and no table scrolls sideways because
   of its columns (`STV-045`, `STV-049`, `STV-050`, `STV-052`).
5. The requirements, the changes, the interface catalog, and the journeys are tables. Only the parts marked in
   `output.page` are folded, no requirement is, and print shows everything (`STV-049`, `STV-051`).
6. Two runs give the same bytes on Linux, macOS, and Windows, and `git status` shows no change (`STV-018`).
7. An unknown version: exit 1 `page.unknown`. No version, or the same one twice: exit 2 (`STV-017`,
   `STV-019`).
8. Five versions with 100 requirements each: the page is there within 10 seconds (`STV-046`).

## V6 The rules are in the bundle

1. The skill for specifications tells an agent the five sections, the required views, and the page
   (`STV-035`).
2. The diagram rules name the views `flow` and `network` (`STV-035`).

## Verification

The journeys above are the acceptance tests. Unit tests cover the cases of each message.

| Requirements | Method | Proof |
|---|---|---|
| `STV-001`, `STV-003`, `STV-004`, `STV-006`, `STV-008`, `STV-010`, `STV-031`, `STV-032`, `STV-033`, `STV-037`, `STV-039`, `STV-041`, `STV-042` | test | V2 |
| `STV-002`, `STV-003`, `STV-005`, `STV-009`, `STV-011`, `STV-040`, `STV-043` | inspection | reviewer (`STV-012`) |
| `STV-007` | test | unit tests of `specs.view-file` |
| `STV-012` | inspection | findings in the review record |
| `STV-013`, `STV-014`, `STV-015` | demonstration | V1 |
| `STV-016` | inspection | text of the Git standard is unchanged |
| `STV-017` | test | V1, V5 |
| `STV-018`, `STV-019`, `STV-027`, `STV-029`, `STV-030`, `STV-036`, `STV-045`, `STV-046`, `STV-049`, `STV-050`, `STV-051`, `STV-052` | test | V5 |
| `STV-020`, `STV-021`, `STV-024` | test | V1 |
| `STV-022`, `STV-023`, `STV-038`, `STV-044` | test | V3 |
| `STV-025`, `STV-026` | test | V4 |
| `STV-028` | test, demonstration | V5, automated accessibility check, and a pass by keyboard and screen reader |
| `STV-034` | inspection | code review |
| `STV-035` | inspection | V6 |
| `STV-047` | demonstration | first approval after the release |
| `STV-048` | demonstration | trial with two people, recorded in the development note of RM-47 |
