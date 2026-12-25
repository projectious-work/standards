# RM-36 Audit skill for ISO 27001

## 2026-12-25 Implementation

- **Scope:** the section `Evidence audit` in the ISO/IEC 27001 control mapping
  (`ISO-006` to `ISO-016`) and the generated skill `s-iso-audit`.
- **One repository per audit:** the evidence lies in the pull requests, releases, and
  settings of one repository. Reports have the same tables, so they can be compared.
- **The audit only reads:** a record made during the audit would prove nothing about
  the audited period.
- **Always-on text:** the new description fits because the descriptions of
  `s-security`, `s-model-routing`, `s-standard-design`, and `s-learn` became shorter.
- **No command:** most evidence is free text in pull requests and on the host, which
  the offline tool `standards.py` cannot read or judge.
- **Version:** a minor release is enough, because the rules bind only someone who
  carries out an audit.
- **Trial:** the ten conformity checks were tried on this repository. The trial led to
  the rule for periods without a case that needs a record (`ISO-010`). The controls
  were derived only from the rows; their other rules were not checked.
