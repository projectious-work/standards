# RM-71 Project checks built from the standards

## 2026-12-28 Skill

- **Origin:** `docs/ideas/2026-12-27-project-checks-from-standards.md`, with the trial in
  processkit.
- **Scope:** the section `Checks built from the standards` in the verification standard
  (`VER-054` to `VER-062`) and the generated skill `s-project-checks`. `VER-053` is used by
  another change.
- **From the trial:** look at existing checks first (`VER-057`), write down how a rule is
  read (`VER-056`), and go through the first findings before a check may block a merge
  (`VER-061`). In the trial, 32 of 41 findings came from a strict reading of one rule.
- **No sample program:** the owner wants a check that fits the project exactly. A sample
  would be copied together with layers and rules that the project does not have.
- **Where the check runs:** in the local gate (`VER-002`). The check matrix (RM-70) can
  call it later.
- **Always-on text:** 1,088 of 1,100 words. The descriptions of `s-architecture-decision`,
  `s-host-gated-release`, `s-design-system`, `s-public-docs`, `s-operations`,
  `s-security-review`, and `s-security-test` became shorter.
- **Version:** a minor release is enough, because the rules bind only someone who builds
  such a check.
- **Skill choice:** a sub-agent that saw only the descriptions (Opus 5.6) chose the expected skill
  in 68 of 68 sample tasks, two of them new.
- **Not tried:** whether agents build better checks with the skill than without
  (`ABL-056`), and languages other than Python.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-71, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.
