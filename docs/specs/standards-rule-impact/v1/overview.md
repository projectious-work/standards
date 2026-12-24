# standards-rule-impact: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v8`. Roadmap item RM-45; idea
`docs/ideas/2026-12-24-rule-impact-command.md`.

## Goal

Whoever changes a rule sees first which rules, skills, specifications, and files depend on it.

## Decisions

- **Direct citations only.** The command does not follow a chain of citations. The result would soon hold
  half of the standards, and the reader can ask again for a rule in the list.
- **Citations by ID.** A text that repeats a rule without its ID, or links only to a heading, is not
  found. The standards cite by ID (`STD-013`).
- **Ranges count.** `ABC-001` to `ABC-009` also cites `ABC-005`. A plain text search misses this.
- **Newest version of a specification.** Older versions are frozen and never change, so the command only
  counts their citations.
- **Exit status 0 without citations.** A rule that nobody cites is a normal result. The number of
  searched files shows that the search took place.

## Risks

- The list can be long for a rule that many files cite. The groups put the places that matter most first.
- A text that comes after a rule without a heading in between belongs to that rule, even where the author
  meant it for the whole section.

## Trace: architecture requirements to feature requirements

| STA | STI |
|---|---|
| `STA-065` | `STI-001` to `STI-012` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-048` (concept) | `STI-001` to `STI-012` |
