# RM-33 Checks and reviews of all specifications together

## 2026-12-24 Implementation

- **Scope:** `SPL-047` to `SPL-051` and the module file `specs/landscape.py`.
- **Specification:** none changes. `STA-045` lets `check-specs` follow `SPL-042`.
- **Cycles:** need no check, because the kinds allow a `basis` in one direction only.
- **Overlap:** shared word trigrams of 60%, as for the rules of the standards. It
  finds repeated wording, not the same idea in other words; the review does that.
- **Result here:** nine warnings about repeated requirements between six current
  specifications, none about size. They go into the first review (`SPL-050`), which
  is due before v5.0.0.
- **Frozen versions:** get warnings only, because they cannot be repaired.
