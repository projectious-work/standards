# Changes from standards-git-graph@v1

Rationale: the history page has the look of the company and can be read on a phone (roadmap item RM-51).

- Added: `STG-019` (look from the theme), `STG-020` (two colors), `STG-021` (main line), `STG-022` (narrow page), `STG-023` (heading and help), `STG-024` (without tool or theme).
- Changed: `STG-007` (color of the dashed line), `STG-010` (drawn legend), `STG-016` (typefaces and images of the theme as data), `STG-018` (320 instead of 360 CSS pixels, contrast).
- Retired: none.

Files that differ from v1: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`, answers, views), `requirements.md` (the requirements, terms, scope, security, title, basis), `interfaces.toml` (input `theme`, `command.git-graph`, `mark.line`, `text.legend`, the entries under "Added in v2"), `journeys.md` (G1, G5, G6, table of the proofs, title), `overview.md` (every section, title, basis), `summary.md`, new pictures `design/history.png`, `design/history-before.png`, `design/history-company.png`, `design/phone.png`, `design/phone-before.png`; removed, they stay in v1: `design/option-fetch.png`, `design/option-host.png`, `diagrams/flow.toml`, `diagrams/sequence.toml`.
