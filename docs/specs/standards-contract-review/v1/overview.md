# standards-contract-review: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v9`. Roadmap item RM-47; idea
`docs/ideas/2026-12-25-readable-contracts.md`.

## Goal

The owner approves contracts quickly and still knows what they approve. They asked on 2026-12-25 for a
management summary, a summary in prose, promises, diagrams, and screen designs in each contract, and for an
HTML summary with each review.

## Scope and non-goals

In scope: the readable parts of a specification, the sections it must have, their checks, and the page.

- The tool does not judge whether a text is true or easy to read, and it does not translate.
- The page collects no comments and no approvals. A page service or the pull request does that.
- Specifications that are already frozen are not changed.
- Reviews of code and of all specifications together (`SPL-050`) keep their own form.

## Success criteria

- Two people who do not know a contract can say after three minutes what it is about, what changes, and what is
  to be approved (`STV-048`).
- In the first five approvals after the release, nobody asks back what exactly is being approved. The
  comments and messages of these approvals show it.

## Assumptions and dependencies

- The person who approves has a current browser. No network is needed.
- The agent can draw Mermaid as SVG. If not, the page shows the source of the diagram.
- `standards@v8` and `standards-architecture@v9` freeze first.

## What existed before

| Asked for | State in the rules | Gap |
|---|---|---|
| HTML summary with each review | none | command and rule |
| Management summary, prose summary | `overview.md` without a fixed form | new file with a fixed form |
| What changed | `CHANGES.md` lists IDs and files | old and new text side by side |
| What to approve | the owner's approval is required (`SPL-037`), its subject is not described | own section |
| Promises | requirements and journeys, in technical words | own section with citations |
| C4 diagrams | required for an architecture (`ARC-047`), checked by nobody | required and checked |
| Flow, sequence, deployment diagrams | allowed (`ARC-052`), a flowchart is not named | required per kind |
| Network diagram | none | new view kind |
| Test descriptions | acceptance journeys | which requirement is proven how |
| Risks, open points, assumptions, success criteria, rollback | free text in some overviews | required and checked |
| Screen designs | mockups for user-facing behavior (`SDD-013`), folder `design/` | listed, checked, shown in the summary |

## Decisions and alternatives

- **The summary is a file of the version.** It is reviewed and frozen with the contract. A summary written
  only for the page could say something else than the contract. It is a separate file, not the start of
  `overview.md`, so that a check can find its sections.
- **Fixed English headings in the source.** The tool finds the sections by them, as it does with
  `## Security and data`. A translation has headings of its own.
- **A missing view is written down.** A rule such as "where necessary" is easy to overlook; an entry with a
  reason is not.
- **The page is generated and not committed.** It repeats the version, so a committed copy could only become
  outdated. The command prints it, and the caller decides where it goes.
- **The tool draws no diagrams.** Drawing Mermaid needs a browser, and the tool uses only the Python
  standard library (`STA-001`). The agent draws the SVG, and a digest shows when it is out of date. This is a
  surface that cannot render the source, as `ARC-051` requires for a committed image.
- **The fingerprint equals the hash of the later freeze file.** The approval then fits the frozen version
  without another file or format.
- **No script, and only background is folded.** The page can hold text from anyone who changes the repository, so
  it runs nothing. Links lead to requirements, and links into folded text depend on the browser, so
  requirements stay open. Folding the rest makes the page about half as long.
- **One summary for the whole request.** Three summaries one after the other repeat themselves. One set of tables
  with the rows grouped by version is read once.
- **Tables on the page, lists in `requirements.md`.** The owner asked for tables wherever an ID and a text stand
  together. In Markdown a table row is one line, so a changed word in a long requirement would mark the whole line
  in each comparison, and frozen versions use lists. The command turns the lists into tables. The short parts of
  `summary.md` are tables in the source too.
- **The required sections come from established templates** (section "Sources"). They go into the files that
  exist. A file for each section would scatter the contract, and one new file for all would repeat the
  overview.
- **The test description is a table that covers every requirement.** The journeys alone do not show which
  requirement nobody tests.
- **Own page instead of the page of one vendor.** Claude Code can publish pages with comments, but the
  standards depend on no agent product (`STS-005`). The page is plain HTML and can be handed over there
  (`STV-047`).
- **Images stand in `summary.md` itself.** Whoever opens the file on the git host sees the most important
  screens there too, not only on the page.

### Alternatives for the page

| Alternative | Makes easy | Costs | Wins when |
|---|---|---|---|
| A: one page, summary first (chosen) | reading from the top, stopping at any point, printing, searching | a long page | the reader wants the result first and details only sometimes |
| B: tabs | a short view, a direct jump | content behind tabs is overlooked, search and print need extra work | readers return often to one part |
| C: step by step | guidance, one thought at a time | many clicks, no overview | an untrained reader approves once |

The mockups are in `design/`. The owner approves A with this version (`SDD-014`).

## Risks

| Risk | Level | Response |
|---|---|---|
| A summary hides something or is wrong; the tool compares only citations | medium | The reviewer compares it with the contract (`STV-012`), and the page shows the differences the tool found itself (`STV-023`) |
| More work per version; authors fill sections without thinking | medium | A small change copies the sections and views and edits a few lines; one sentence is enough where a section does not apply |
| A page on a page service reaches the wrong people | medium | Limit by data class and by access (`STV-047`) |
| Someone hands over a forged page | low | The approval records the fingerprint, which anyone can compute again (`STV-015`) |
| The limits of 300 and 800 words are not measured | low | They only cause a warning and can change with the next version |

## Open points

None. The owner decides on the release together with the approval; it changes no requirement.

## Release and rollback

New versions must have the new parts, in every repository that uses the standards. That is a major version.
Frozen versions need no change. If the feature proves wrong, a repository stays on the previous release of the
standards. Files that already hold the new parts stay valid there, because the old check ignores them.

## Sources

Read on 2026-12-25. The sections were compared with these templates; no text or code was copied.

| Section here | Found in |
|---|---|
| Goal, scope and non-goals | ISO/IEC/IEEE 29148:2018 (9.6.2, 9.6.3), Google design docs, Kubernetes KEP |
| Success criteria | GitHub Spec Kit |
| Assumptions and dependencies | ISO/IEC/IEEE 29148:2018 (9.6.8), GitHub Spec Kit |
| Decisions and alternatives | Google design docs, KEP, Rust RFC, arc42 (9) |
| Risks | KEP, arc42 (11) |
| Open points | Rust RFC ("Unresolved questions") |
| Quality | ISO/IEC/IEEE 29148:2018 (9.6.13, 9.6.14, 9.6.18), arc42 (10) |
| Verification | ISO/IEC/IEEE 29148:2018 (9.6.19), KEP ("Test Plan") |
| Release and rollback | KEP ("Rollout, Upgrade and Rollback Planning") |

- [ISO/IEC/IEEE 29148:2018, table of contents](https://www.din.de/de/mitwirken/normenausschuesse/nia/veroeffentlichungen/wdc-beuth:din21:299567544/toc-3025650/download)
- [KEP template](https://github.com/kubernetes/enhancements/blob/master/keps/NNNN-kep-template/README.md)
- [Spec Kit template](https://github.com/github/spec-kit/blob/main/templates/spec-template.md)
- [Rust RFC template](https://github.com/rust-lang/rfcs/blob/master/0000-template.md)
- [Design docs at Google](https://www.industrialempathy.com/posts/design-docs-at-google/)
- [arc42 overview](https://arc42.org/overview)
- For the layout of the page: the example "Implementation plan", "PR writeup
  for reviewers", and "Weekly status" of [The unreasonable effectiveness of HTML](https://thariqs.github.io/html-effectiveness/) (one short
  summary for the whole page, a strip of figures, before and after, tables with short cells, risks with level, open
  questions with who decides, details behind a fold) and
  [artifacts in Claude Code](https://code.claude.com/docs/en/artifacts) (comments on a page).

## Trace: architecture requirements to feature requirements

| STA | STV |
|---|---|
| `STA-066` | `STV-017` to `STV-030`, `STV-036` to `STV-038`, `STV-044` to `STV-046`, `STV-049` to `STV-051` |
| `STA-067` | `STV-001` to `STV-011`, `STV-031` to `STV-034`, `STV-039` to `STV-043` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-049`, `STS-050` (concept) | `STV-001` to `STV-016`, `STV-035`, `STV-039` to `STV-043`, `STV-047`, `STV-048` |
