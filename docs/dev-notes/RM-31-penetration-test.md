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

## 2026-12-26 Second test, for v5.1.0

- **Scope (`SCT-022`):** the surfaces changed since v5.0.0, and the reproduced cases of the
  first test again.
- **Target:** local clones of `main` at `8fdf6f1` and disposable repositories. The tester, an
  agent, wrote none of the tested code (`SCT-024`).
- **Surfaces and results:**

| Surface | Result |
|---|---|
| Operated parts of the page of `spec-page`, also `--hosted` | no script of a text ran in Chromium, with and without the Content Security Policy; hidden characters in 15 places are marked; every text that the fingerprint covers is shown; 414 frozen versions with wrong types and 16 long inputs gave no traceback, each page in under 2 seconds |
| Program of a prototype | the browser checks of `scripts/tests/browser/` pass in Chromium: no request, packet, window, or clipboard access |
| `change-review` | 20 hostile file names are listed, each omission is found, and a replaced object hides nothing; options as `--base` and commands in the git configuration do nothing |
| `release-tag` | changed files and file modes are refused, hooks do not run, and the tag record takes no line break or hidden character; F16 |
| `git-graph.py` | hostile commits, authors, branches, themes, and pull requests run nothing; 6,000 pull requests take 1 second |
| `model-charts` | hostile names of earlier models run nothing; 3,000 of them take 1 second; a symlink as target is refused |
| Cases F1 to F15 | those of `spec-page` and of its drawings repeated with the scripts of the first test, the others by their unit tests: still fixed |

- **Findings,** both `reproduced`:

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| F16 | low | A deeply nested `package.json` ended `release-tag` with a traceback; no tag was set | fixed, retested |
| F17 | info | A changed file whose name consists of blanks only can never count as reviewed in `change-review`, because its contract refuses blank texts. The check fails and lets nothing pass | accepted; for the next version of the contract |

- **Static analysis:** `bandit` reports only the calls of git, as in the first test; a search
  for secrets in the files git tracks found none.
- **Not covered:** browsers other than Chromium; RM-55 tried Firefox and WebKitGTK.

## 2026-12-29 Third test, for the release after v5.2.0

- **Scope (`SCT-022`):** the surfaces changed since v5.2.0, and the reproduced cases of the
  earlier tests again.
- **Target:** local clones of `main` at `0f35071` with the updated templates, and disposable
  repositories. The tester, an agent, wrote none of the tested code (`SCT-024`).
- **Surfaces and results:**

| Surface | Result |
|---|---|
| `check-plan` | 30 unusual or hostile proofs, nine files such as `/dev/zero` and a pipe, and eleven names of commits: no wrong proof passed, no option reached git; a replaced commit hides nothing; a `standards.toml` that links to a file outside is refused and not shown; F18 |
| `release-tag --proof` | without a proof, with a skipped core check, or with the proof of a merge there is no tag; a reason of a skip cannot add a line such as `Approved-by` |
| `adherence` | hostile lines in messages are counted as not readable or left out, and only their commit and line are shown; 100,000 commits take 1 second; F19 |
| `new-project` | hostile languages, names, and module paths are refused; hostile folder names are quoted in the printed `cd` command; links, the standards repository, and folders that are not empty are refused; an existing `LICENSE` and `.git` stay |
| Commands in the git configuration and hooks | none ran in `check-plan`, `adherence`, `check`, and `change-review` |
| Cases of the second test | repeated with its scripts for `change-review`, `release-tag`, `git-graph.py`, `model-charts`, and the operated parts of the approval page: no change. The 414 versions with wrong types were not repeated |
| Cases F1 to F15 | by their unit tests: still fixed |

- **Findings,** both `reproduced`:

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| F18 | info | The name and the reason of a skipped check may consist of letters that look blank, such as U+3164, so that nobody sees who skipped it. It does not work for the core at a release | accepted; for the next version of `standards-check-matrix` |
| F19 | info | 300 messages with 20,000 names each keep `adherence` busy for 23 seconds. The time grows evenly with the size of the history | accepted |

- **Static analysis:** `bandit` reports only the calls of git, with an argument list.
- **Not covered:** macOS and Windows, and browsers other than Chromium.

## 2026-12-29 Fourth test, for the release after v5.3.0

- **Scope (`SCT-022`):** what changed since v5.3.0. The code of `standards.py`, `git-graph.py`, and
  `build-standards.py` did not change, so their surfaces are the same and were not attacked again;
  the unit tests repeat the earlier cases. New are three scripts that only this repository uses.
- **Target:** a local clone of `main` at `ff4973d` and made-up answers of registries. The tester, an
  agent, wrote none of the tested code (`SCT-024`), but the repair of F20.
- **Surfaces and results:**

| Surface | Result |
|---|---|
| `check-packages.py` | hostile licences and advisories let no package pass; names of answers kept with `--raw` stay in the folder; F20 |
| `trials` | links and pipes in the results of an agent do not get into the ZIP file; an empty or broken log of the safety check does not pass |
| `macos-test.sh` | an unknown or hostile name of a check is refused and runs nothing |

- **Finding,** `reproduced`:

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| F20 | low | The licence or advisory of a locked package could change what the terminal shows, for example add a line "0 findings", and a deeply nested licence ended `check-packages.py` with a traceback. The exit code was right in both cases | fixed, retested |

- **Static analysis:** `bandit` reports the calls of git and of the programs that the scripts start, each
  with an argument list, and the download in `check-packages.py`, whose addresses all start with
  `https://`.
- **Not covered:** a real agent that tries to leave its folder, a run of `macos-test.sh` with hostile
  packages, Windows, and browsers other than Chromium.

## 2026-12-30 Fifth test, for the release after v5.4.0

- **Scope (`SCT-022`):** what changed since v5.4.0: the list of touched tests and checks in
  `change-review`, `--base` of `check-plan`, and Ruff in `scripts/check`. The other surfaces are the same
  and were not attacked again; the unit tests repeat the earlier cases.
- **Target:** a local clone of `main` at `8076d55` with the changes of the release preparation, and
  disposable repositories. The tester, an agent, wrote none of the tested commands (`SCT-024`).
- **Surfaces and results:**

| Surface | Result |
|---|---|
| Names of files and tests with control characters, line breaks, and bytes that are no UTF-8 | stand escaped in the record and in the output; a reason in a record cannot add a line |
| Records that leave out, shorten, or do not answer a touched test, or have wrong types | refused, without a traceback |
| `--base` with options of git, search expressions, and unknown names | refused; no option reached git and no file was written |
| Commands in the git configuration, hooks, filters, and replaced objects | none ran; a replaced file or commit hides nothing |
| Hiding a weaker test with `.gitattributes` or with an entry point that the change removes | listed all the same |
| `standards.toml` of the target branch: wrong types, no UTF-8, deeply nested, a link to a file outside, 5 MB | no traceback, nothing of the file outside is shown, at most 1 second |
| Files of nearly 1,000,000 bytes that almost fit the patterns, 47 forms for 25 kinds of files | at most 4 seconds for a file in two states |

- **Findings:** none.
- **Static analysis:** `bandit` reports the calls of git and of the programs that the scripts start, each
  with an argument list, the download in `check-packages.py`, whose addresses all start with
  `https://`, a bracket that it takes for a password, and the name of a folder in the trials.
- **Not covered:** macOS and Windows, and browsers other than Chromium. uv checks the download of Ruff
  against the index of PyPI, not against a checksum in this repository.
