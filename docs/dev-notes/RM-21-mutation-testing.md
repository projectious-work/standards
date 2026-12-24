# RM-21 Mutation testing shows whether tests find faults

## 2026-12-24 Implementation

- **Scope:** `VER-047` in the verification standard.
- **No threshold:** a fixed score invites tests written for the score, and some
  faults do not change the behavior.
- **Limited to changed critical code,** because full runs are slow and all gates
  run locally (`VER-002`).
- **Tools:** not named; they belong in the language guides once used.
- **No tool check:** `standards.py` does not verify the rule.
