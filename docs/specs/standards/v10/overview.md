# standards: overview (concept, v10)

Non-normative.

## Changes from v9

`STS-052` lets the tool list the files of a change and check the record of its review (roadmap item RM-62). Until now
nobody could see which files a reviewer had left out. The owner adopted the proposal on 2026-12-26.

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
- **A meta-standard and a bootstrap path** let the owner extend the bundle by its own rules and let
  others reuse the method without the company content.

## Scope and non-goals

- MCP servers, tool catalogs, and marketplaces are separate products; the standards may state how
  to build or run them but never ship them.
- The base list names providers of models, not tools, versions, or prices, so `STS-008` holds. Market
  data belongs to the projects.
- The product guides; it does not enforce policy at runtime, host anything, or replace review.
- Company strategy and customers are out of scope; the text is public.
- Architecture decisions (module layout, file formats beyond those public today, how `new-standard`
  and `new-bundle` work) belong to the architecture specification (`standards@v10` basis).

## Success criteria

- A repository adopts a release in one pull request, and its `check` exits 0 (`STS-016`, `STS-021`).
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
| A forged release is installed | low | Accepted: the consumer reviews the install diff in a pull request |

## Open points

None. The questions of the architecture are listed there.

## Release and rollback

`STS-052` adds a command that nobody has to use: the release is minor. A repository that goes back to an older
release reviews its changes without the record.

## Decisions of 2026-12-06 reflected here

Always-on cap raised from 900 to 950 words; `standard-design.md` and `s-standard-design` added;
bundle bootstrapping in scope (standalone replacement with neutral skeletons, no layering); the repository follows concept, architecture, feature.
`scripts/standards.py` still enforces 900 words until the implementing feature lands.
