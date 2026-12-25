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
- **Target:** local clones of `main` at `c25ad0d`, then the page of `spec-page`
  (RM-47) at `d01b390`, retested at `f0ca97a`, and disposable repositories. The
  tester, an agent, wrote none of the tested code (`SCT-024`).
- **Goals:**

| Goal | Result |
|---|---|
| Write or remove outside the repository | reached: F1, F2 |
| Run a command | not reached: git options as `--base`, `core.fsmonitor`, hostile names |
| Read a file outside and show it | reached: F6, F8 |
| Run code in the browser | not reached: `git-graph.html` with markup in commits, authors, and branches; the page of `spec-page` in Chromium, also without its Content-Security-Policy, with scripts, links, attributes, and SVG |
| Change what a terminal shows | reached: F3 |
| Crash or slow down a check | reached: F4, F5, F9 |
| Hide from a person what they approve | reached: F7 |

- **Findings,** all `reproduced`:

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| F1 | medium | `install` and `sync` wrote skills through a symlinked `.agents` or `.claude` to a directory outside the repository | fixed, retested |
| F2 | medium | `git-graph.py` overwrote the target of a symlink named `git-graph.html`, its default output | fixed, retested |
| F3 | low | Messages printed control characters from names and keys unescaped | fixed, retested |
| F4 | low | Deeply nested TOML or YAML ended a check with a traceback | fixed, retested |
| F5 | low | A text of 240 KB with broken links kept `check-specs` busy for more than 25 seconds | fixed, retested: under 2 seconds |
| F6 | low | `check` and `config` read `standards.toml` and `roadmap.yaml` through a symlink to a file outside, and messages can quote its values | fixed, retested |
| F7 | medium | The page of `spec-page` did not show all that its fingerprint covers: words behind an opening code fence, invisible characters, and further files of a first version. It showed a catalog that git ignores and the fingerprint leaves out | fixed, retested |
| F8 | low | `spec-page` read `requirements.md` of the previous version through a symlinked version directory | fixed, retested |
| F9 | low | A wide table of 25 KB with short rows became a page of 180 MB, and 600 runs of backticks took 13 seconds | fixed, retested: each under 3 seconds |

- **Left as it is:** a single joiner or variation selector after a character
  that is not Latin stays invisible, because emojis and some scripts need it. It
  cannot carry readable text.
- **Static analysis:** `bandit` reports only the calls of git, with an argument
  list; accepted by design (`STA-052`).
