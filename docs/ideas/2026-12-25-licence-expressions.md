---
title: Licence rules for several licences and embedded content
status: adopted
recorded: 2026-12-25
source: licence review of a product repository, proposed by the owner
roadmap: RM-60
---

## Problem or opportunity

- No rule says how a component with several licences is classified, for example
  `MPL-2.0 OR Apache-2.0`.
- Unlicense, BlueOak-1.0.0, and Unicode-DFS-2016 are in no row of the licence table, so
  `SSC-011` forbids them. Common npm packages carry them: `robust-predicates` (Unlicense)
  and `graceful-fs` (BlueOak-1.0.0).
- A package can contain fonts, icons, or binaries under a licence that it does not declare.
- Finished programs often lack the licence notices of their components.

## Proposal

- One rule for `OR` and `AND` (`SSC-033`), and the three licences in `SSC-008`.
- SSPL-1.0 and the CC-BY-NC licences as named examples in `SSC-010`.
- Two recommendations: record embedded content (`SSC-034`), ship the notices (`SSC-035`).

## Decision

The owner adopted the idea on 2026-12-25 for v5.1.0. A patent review for video and audio
codecs is left out: it is a legal question, not a licence rule.

## Open questions

- Should `SSC-034` and `SSC-035` become mandatory in the next major version?
- How are SPDX exceptions (`WITH`) classified, for example
  `Apache-2.0 WITH LLVM-exception`?
