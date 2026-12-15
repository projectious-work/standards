# RM-4 Architecture decision and review skill

## 2026-12-15 Standard and skill written

- **Roadmap item:** RM-4, `in_progress`, target 3.2.0. Readers: maintainers
  of the standards and agents that choose or review architecture styles.
  Idea: `docs/ideas/2026-12-13-architecture-decision-skill.md`.
- **Scope:** new standard `architecture-style-decisions.md` (`ASD-001` to
  `ASD-017`), read on demand by `s-architecture`; procedure skill
  `s-architecture-decision` from `## Deciding an architecture style`;
  `ARC-069` to `ARC-071` in the architecture standard.
- **Decisions:**
  - A standard of its own (`ASD`) instead of more `ARC` sections: the
    catalogue and budget tables are long and needed only when a style is
    chosen, so they are read on demand and keep `s-architecture` small.
  - Style notes are sections of the one standard, not one file per style:
    each extra file would be a standard with its own required sections and
    prefix. The procedure tells the agent to read only the candidate styles.
  - No script computes the budget: the agent shows its working (`ASD-011`)
    and the ADR front matter makes the numbers recomputable (`ASD-017`).
  - Severity scale of its own (`high`, `medium`, `low`, `info`), because the
    `SEC-022` meanings are about exploitability.
  - Ratings and points are our own first calibration (`ASD-003`); the
    company names and repositories of the source plan were not taken over.
  - A direct standards change through `s-standard-design`, as RM-1 and RM-3
    (`specs: []`).
- **Always-on words:** the new description and the `s-architecture` change
  fit within the 1,100-word cap of RM-2.
- **Follow-up:** calibrate ratings and points in Review mode on the
  company's own repositories; architecture katas stay an open idea
  (`docs/ideas/2026-12-13-architecture-katas.md`); RM-5 adds a
  simulation-core style.

## 2026-12-15 Released in v3.2.0

- Status `released`, release v3.2.0. Verification at the release commit:
  `sync --check --release --base v3.1.0` exit 0, `check-specs` ok, unit
  tests 280 OK (2 skipped), always-on words 970 of 1,100.
