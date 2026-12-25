# RM-31 Penetration test and security gate before a release

## 2026-12-24 Implementation

- **Scope:** `SCT-022` to `SCT-025` in the skill `s-security-test`.
- **No new skill:** the always-on text is limited, and another planned skill needs
  the room. The description now names penetration test and red team.
- **Every release, scaled:** the full scope before a major release and every 12
  months; otherwise the changed surfaces.
- **Open medium findings block a release,** as `SEC-022` already says for the fix.
- **No tool check:** the gate is evidence in the release record.

## 2026-12-25 First test, for v5.0.0

- **Plan:** `docs/guides/security-test-plan.md` is new; `SCT-007` requires it.
- **Target:** local clones of `main` at `c25ad0d` and disposable repositories. The
  tester, an agent, wrote none of the tested code (`SCT-024`).
- **Not tested yet:** the page of `spec-page` (RM-47), which was not on `main`.
  It is tested before the release.
- **Goals:**

| Goal | Result |
|---|---|
| Write or remove outside the repository | reached: F1, F2 |
| Run a command | not reached: git options as `--base`, `core.fsmonitor`, hostile names |
| Read a file outside and show it | reached: F6 |
| Run code in the browser | not reached: `git-graph.html` with markup in commits, authors, and branches |
| Change what a terminal shows | reached: F3 |
| Crash or slow down a check | reached: F4, F5 |

- **Findings,** all `reproduced`:

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| F1 | medium | `install` and `sync` wrote skills through a symlinked `.agents` or `.claude` to a directory outside the repository | fixed, retested |
| F2 | medium | `git-graph.py` overwrote the target of a symlink named `git-graph.html`, its default output | fixed, retested |
| F3 | low | Messages printed control characters from names and keys unescaped | fixed, retested |
| F4 | low | Deeply nested TOML or YAML ended a check with a traceback | fixed for TOML, retested; YAML in pull request 101 |
| F5 | low | A text of 240 KB with broken links kept `check-specs` busy for more than 25 seconds | fixed, retested: under 2 seconds |
| F6 | low | `check` and `config` read `standards.toml` and `roadmap.yaml` through a symlink to a file outside, and messages can quote its values | fixed, retested |

- **Static analysis:** `bandit` reports only the calls of git, with an argument
  list; accepted by design (`STA-052`).
