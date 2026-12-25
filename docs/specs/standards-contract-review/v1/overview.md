# standards-contract-review: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v9`. Roadmap item RM-47; idea
`docs/ideas/2026-12-25-readable-contracts.md`.

## Goal

The owner approves contracts quickly and still knows what they approve. They asked on 2026-12-25 for a
management summary, a summary in prose, promises, diagrams, and screen designs in each contract, and for an
HTML summary with each review.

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
| Screen designs | mockups for user-facing behavior (`SDD-013`), folder `design/` | listed, checked, shown in the summary |

## Decisions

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
- **No script and nothing folded.** The page can hold text from anyone who changes the repository, so it runs
  nothing. Without a script, links into folded text and printing it depend on the browser. The full
  contract stands at the end instead, where it does not disturb.
- **Images stand in `summary.md` itself.** Whoever opens the file on the git host sees the most important
  screens there too, not only on the page.

## Alternatives for the page

| Alternative | Makes easy | Costs | Wins when |
|---|---|---|---|
| A: one page, summary first (chosen) | reading from the top, stopping at any point, printing, searching | a long page | the reader wants the result first and details only sometimes |
| B: tabs | a short view, a direct jump | content behind tabs is overlooked, search and print need extra work | readers return often to one part |
| C: step by step | guidance, one thought at a time | many clicks, no overview | an untrained reader approves once |

The mockups are in `design/`. The owner approves A with this version (`SDD-014`).

## Risks

- **A summary can hide something.** The tool compares only citations, not meaning. The reviewer checks the
  rest (`STV-012`), and the page shows the differences the tool found itself (`STV-023`).
- **More work per version.** A small change copies the views of the previous version and changes a few lines
  of the summary.
- **The limits of 300 and 800 words** are starting values, not measured ones. They only cause a warning.

## Release

New versions must have the new parts, in every repository that uses the standards. That is a major version.

## Trace: architecture requirements to feature requirements

| STA | STV |
|---|---|
| `STA-066` | `STV-017` to `STV-030`, `STV-036` to `STV-038` |
| `STA-067` | `STV-001` to `STV-011`, `STV-031` to `STV-034` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-049`, `STS-050` (concept) | `STV-001` to `STV-016`, `STV-035` |
