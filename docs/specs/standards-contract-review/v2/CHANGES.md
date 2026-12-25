# Changes from standards-contract-review@v1

Rationale: the reading trial of the first page led to a page whose parts follow the content of the contract, with
drawings made from data and a look of its own file (roadmap item RM-47).

- Added: `STV-053` to `STV-057` (choice of the parts), `STV-058`, `STV-059` (options and plan), `STV-060` to
  `STV-062` (drawings), `STV-063` to `STV-065`, `STV-069`, `STV-070` (theme), `STV-071` (bundle
  without a rulebook), `STV-066` (header), `STV-067` (list of the
  answers), `STV-068` (links and ids, before in `STV-024`).
- Changed: `STV-001`, `STV-002`, `STV-003`, `STV-006`, `STV-007`, `STV-009`, `STV-010`, `STV-012`, `STV-014`,
  `STV-020`, `STV-021`, `STV-022`, `STV-023`, `STV-024`, `STV-025`, `STV-026`, `STV-028`, `STV-029`, `STV-030`,
  `STV-032`, `STV-033`, `STV-034`, `STV-035`, `STV-036`, `STV-037`, `STV-038`, `STV-039`, `STV-044`, `STV-045`,
  `STV-049`, `STV-051`.
- No longer required: fixed views for each kind of specification (table `required_views`); the answers decide
  (`STV-006`, `STV-054`), and the reason of a no replaces most entries `none`. No longer accepted in new versions:
  diagrams in Mermaid or Structurizr DSL (`STV-007`). No longer shown: the figures in the header (`STV-044`).
- Retired: `STV-008` (drawings are data, so there is no image that can be out of date).

Files that differ from v1: `SPEC.toml`, `requirements.md`, `interfaces.toml`, `journeys.md`, `overview.md`,
`summary.md`, `design/check-specs.txt`; new: `CHANGES.md`, `design/page-company.jpg`, `design/page-neutral.jpg`,
`design/page-before.jpg`; removed: `design/a-one-page.svg`, `design/b-tabs.svg`, `design/c-steps.svg`.

The diagrams are drawings as data now. New: `diagrams/flow.toml`, `diagrams/sequence.toml`; removed:
`diagrams/flow.mmd`, `diagrams/flow.svg`, `diagrams/sequence.mmd`, `diagrams/sequence.svg`.
