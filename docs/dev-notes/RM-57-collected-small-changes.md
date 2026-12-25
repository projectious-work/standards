# RM-57 Small changes during a phase share one approval

## 2026-12-25 Implementation

- **Scope:** `SDD-059` with MAY, and a pointer to it in `GIT-028`. `SDD-002` stays the way
  outside an active phase.
- **What stays:** frozen versions are never edited (`SPL-038`), the owner approves every
  content (`GIT-074`), and only frozen versions reach `main` with the implementation
  (`SPL-039`). Changes of `SDD-003` are not small.
- **Accepted risk:** work starts from a draft. If the owner changes it in the approval, part
  of the work is done again.
- **Not tried yet:** no phase has used the rule.
