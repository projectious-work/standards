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
  (RM-47) at `d01b390`, retested at `f0ca97a`, then its
  redesign at `020673b`, retested at `24d69b3`, `ca0a1d2`, and `68c24c7`, and
  disposable repositories. The tester, an agent, wrote none of the tested code (`SCT-024`).
- **Goals:**

| Goal | Result |
|---|---|
| Write or remove outside the repository | reached: F1, F2 |
| Run a command | not reached: git options as `--base`, `core.fsmonitor`, hostile names |
| Read a file outside and show it | reached: F6, F8, F13 |
| Run code in the browser | not reached: `git-graph.html` with markup in commits, authors, and branches; the page of `spec-page` in Chromium, also without its Content-Security-Policy, with scripts, links, attributes, and SVG |
| Change what a terminal shows | reached: F3 |
| Crash or slow down a check | reached: F4, F5, F9, F12 |
| Hide from a person what they approve | reached: F7, F10, F11, F14, F15 |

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
| F10 | medium | The redesigned page left out text that its fingerprint covers: text of `summary.md` outside its parts, the text of an image that stands alone, `source` and comments of a drawing, and text before the first option. Drawings kept invisible characters | fixed, retested |
| F11 | medium | A theme could change what a person reads: an embedded typeface showed a 9 for each 1, and changed words could stand in black on black | fixed, retested: changed words use checked colors, and a page with embedded typefaces warns in a typeface of the system |
| F12 | low | A list as `file` or `kind` of a view, and a logo name such as `l.svg/`, ended the command with a traceback | fixed, retested |
| F13 | low | `spec-page` read `theme.file` from a `standards.toml` that is a symlink to a file outside | fixed, retested |
| F14 | low | In a translation, the name of the recommended option lost its last words in brackets, and points of one group lost their own names | fixed, retested |
| F15 | low | In a theme that is dark throughout, black text of a transparent picture was almost invisible | reduced: pictures stand on the lighter of the two surface colors |

- **Left as it is:** a single joiner or variation selector after a character
  that is not Latin stays invisible, because emojis and some scripts need it. It
  cannot carry readable text.
- **Residual risks, low:** an embedded typeface can still show other letters. The
  page warns and names the digest of the theme, and `standards-contract-review@v2`
  requires a review of each change of a theme. With a theme that is dark in both
  modes, a transparent picture still stands on a dark ground.
- **Static analysis:** `bandit` reports only the calls of git, with an argument
  list; accepted by design (`STA-052`).

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-31, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
