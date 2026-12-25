# RM-19 Unattended agents run in a limited environment

## 2026-12-24 Implementation

- **Scope:** a new section `## Isolation of running agents` in the agent building
  standard with `ABL-049` to `ABL-051`.
- **Unattended** means that no person confirms the individual actions, so an
  automatic approval mode counts.
- **Fallback:** without a suitable environment the agent runs attended.
- **Repositories that hold agent configuration:** agents may still propose
  changes in a pull request; the running agent does not load them.
- **`ABL-051` is SHOULD,** because separate kernels and throwaway environments
  are not available everywhere.
- **Version:** major (`STD-020`), because products must newly act.
- **No tool check:** `standards.py` does not verify the rules.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-19, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
