# standards: overview (concept, v15)

Non-normative.

## Changes from v14

`STS-052` and `STS-053` make it visible when a change weakens a test or a check (roadmap item RM-79). The rule that
such a change needs a second approval exists since v5.0.0, but nothing found the place. The owner chose this on
2026-12-30 after a comparison with the program Skylos.

## Goal

People and agents in all repositories work by the same rules, and the person who approves a contract
understands it.

## Context

projectious.work runs many repositories worked on by people and AI agents. Rules kept per repository
drift, and agents cannot be briefed from a wiki. This product keeps the rules in one repository, as
Markdown with stable rule IDs, and delivers them as a pinned, vendored release: full standards
(authoritative), generated skills (on demand), and a small always-on block (always loaded).
The three levels follow *Progressive Disclosure*; the always-on cap protects agent context.

## Decisions and alternatives

- **Stable rule IDs** make reviews, exceptions, and control mappings citable, and let a rule be
  retired without breaking references.
- **Vendoring a release** makes a repository's rules reproducible and auditable; upgrades are
  explicit reviewed changes.
- **Stdlib-only tool, no CI, no external process tool** keep the bundle installable anywhere and
  independent of any vendor; gates run locally (`VER-002`).
- **One owner per topic** (*MECE Principle*, *DRY*) keeps one place to change a rule.
- **Templates beside the guides** change together with them and carry one version. One repository per language: rejected
  by the owner, because a forgotten change would go unnoticed.
- **Counts come from the history of a project.** Agents write lines into the message of a merge, as for the proof of the
  checks. A central service that collects numbers: rejected, `STS-007` excludes it.
- **The tool names a place and gives no verdict.** The text of a change does not show why a test was changed. A
  program that decides it: rejected, `STS-007` excludes a policy engine. An external program for it: rejected,
  `STS-003` and `STS-010` keep the tool in one file without other packages.
- **A meta-standard and a bootstrap path** let the owner extend the bundle by its own rules and let
  others reuse the method without the company content.

## Scope and non-goals

- MCP servers, tool catalogs, and marketplaces are separate products; the standards may state how
  to build or run them but never ship them.
- Libraries in a guide are recommendations for code, not a tool catalog (`STS-008`); the template for MCP servers stays
  in its own repository.
- The product does not update a project from a later template; the changelog says what to copy.
- The base list names providers of models, not tools, versions, or prices, so `STS-008` holds. Market
  data belongs to the projects.
- The product guides; it does not enforce policy at runtime, host anything, or replace review.
- Company strategy and customers are out of scope; the text is public.
- Architecture decisions (module layout, file formats beyond those public today, how `new-standard`
  and `new-bundle` work) belong to the architecture specification `standards-architecture`.

## Success criteria

- A repository adopts a release in one pull request, and its `check` exits 0 (`STS-016`, `STS-021`).
- A new project passes its checks before its first own line (`STS-054`).
- A project that switches on the records can name the skill it misses most, and why (`STS-056`).
- In ten reviews, each weakened test or check that the reviewer accepts has an answer in the record (`STS-052`).
- Each approval of a new specification rests on one page that starts with the summary (`STS-050`).

## Assumptions and dependencies

- Agents read `AGENTS.md` and the skills. An agent that does not read them does not follow the rules.
- A git host records the approval of the owner. The tool itself never contacts it.

## Risks

| Risk | Level | Response |
|---|---|---|
| The rules grow until agents no longer follow them | medium | Limit for the always-on text (`STS-015`), one owner per topic (`STS-013`) |
| New required parts slow down small changes | medium | A section that does not apply needs one sentence; old versions stay valid (`STS-049`) |
| An agent names an approval that nobody gave, and the tag records it | low | The tag names person and place, so anyone can look it up; publishing needs the right to push tags (`STS-051`) |
| A reviewer marks files as reviewed without reading them | medium | Accepted: the tool makes gaps visible, not carelessness (`STS-052`) |
| A test is weakened in a way that the text does not show | medium | Accepted: the review reads the diff as before (`STS-052`) |
| Someone writes a proof for checks that never ran | medium | Accepted: the tool makes gaps visible, not false statements. A project can also require the result at its git host (`STS-053`) |
| Agents forget the lines, or load skills only to be counted | medium | The tool names the changes without lines; no count is a target (`STS-056`) |
| Templates get old between releases, or a pinned version turns out to be vulnerable | medium | Update and trial before each release (`STS-054`); a new project updates before its own first release |
| A forged release is installed | low | Accepted: the consumer reviews the install diff in a pull request |

## Open points

None. The questions of the architecture are listed there.

## Release and rollback

Both commands stay optional for a repository: the release can be a minor one. A repository that goes back to an older
release removes the option `--base` from its entry point, because the older release does not know it.
