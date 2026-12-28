---
title: Each push, merge, and release runs the checks it needs
status: adopted
recorded: 2026-12-27
source: owner's request
roadmap: RM-70
---

## Problem or opportunity

The standards name the gates (`VER-017` to `VER-023`), but three things are missing:

- **One place** that says which check runs at which push, merge, or release. A quick fix
  on an `lts/*` line needs less than a release from the same line.
- **A setting** with which a project changes that choice, or makes it simpler.
- **Enforcement.** Today an agent has to remember the checks. Text in `AGENTS.md` alone
  enforces nothing.

It stays without CI (`VER-002`): the checks run locally or in the development container.

## Proposal

### The occasion decides, not only the branch

The target branch is not enough: a fix and a release both merge into `lts/v1`. The source
branch and the target together name one of five occasions.

| Occasion | When | Question it answers |
|---|---|---|
| `push` | Push of `feat/`, `fix/`, `chore/`, `spec/`, or a track branch | Is the state clean enough to share? |
| `merge` | Work branch into `main` | Does `main` stay releasable? |
| `merge-lts` | Work branch into `lts/*` | Is the fix right, and does the old line stay compatible? |
| `release` | `release/*` into `main`, prereleases included | May users get this state? |
| `release-lts` | `release/*` into `lts/*` | May users of the old line get this state? |

A tag has no occasion of its own: it repeats nothing and only asks for the proof of the
release. Generated branches such as `gh-pages` have no checks (`GIT-010`).

### Default matrix

● runs always. ◐ runs only when the change touches it, otherwise it is recorded as not
applicable with the reason (`PRF-036`). – does not run.

| Check | `push` | `merge` | `merge-lts` | `release` | `release-lts` |
|---|:-:|:-:|:-:|:-:|:-:|
| `secrets`: search for credentials | ● | ● | ● | ● | ● |
| `lint`: format, linter, types | ● | ● | ● | ● | ● |
| `tests`: unit and component tests | ◐ | ● | ● | ● | ● |
| `standards`: rules that a program can check | – | ● | ● | ● | ● |
| `docs`: public interfaces described, links, examples | – | ◐ | ◐ | ● | ● |
| `risk`: integration, migration, security, by changed risk (`VER-018`) | – | ◐ | ◐ | ● | ● |
| `compatibility`: interfaces against the last release of the line | – | ◐ | ● | ● | ● |
| `dependencies`: licences and vulnerabilities | – | ◐ | ◐ | ● | ● |
| `matrix`: all supported versions and platforms | – | – | – | ● | ● |
| `performance`: measurement against the last release of the line | – | – | – | ◐ | ◐ |
| `build`: artifacts for every target, installed and started | – | – | – | ● | ● |

- **Tests at `push`** cover the changed parts. On `<name>-tests` branches the new
  acceptance tests are expected to fail and are left out (`GIT-027`).
- **Only specifications or documentation changed:** the ◐ checks fall away by themselves;
  `standards` includes the check of the specifications.
- **Performance** is a measurement with a limit, for projects with a performance target
  (`ARC-068`). Profiling is the search for the cause when the measurement fails, and
  belongs to RM-68; it is no gate.
- **Major releases** also need what other rules ask for, such as the penetration test
  (`SCT-022`).
- **A hotfix** uses the normal row of its target. That row is already short, and the
  release that delivers the fix runs the rest.

### Setting in the project

The names of the checks are the same everywhere; the commands behind them belong to the
project. `standards.toml` holds only the differences from the default:

```toml
[checks]
preset = "standard"             # or "light"
runner = "scripts/check"        # the one entry point of the project

[checks.push]
tests = "always"                # always | changed | never

[checks.release]
performance = "always"
```

There are three ways to make it simpler:

1. **Preset `light`**, for small projects and prototypes: nothing at `push` except
   `secrets`; `lint` and `tests` at a merge; in addition `dependencies` and `build` at a
   release.
2. **A single cell**, as above, for good.
3. **Once:** `scripts/check merge --skip docs --reason "..."`. The proof lists the
   skipped check. A person decides (`GIT-075`), and the next release runs it in any case.

A core cannot be switched off by a setting: `secrets` at every occasion, `tests` at every
merge and release, and `dependencies` at every release. Less than that needs an exception
with a reason, an approver, and an expiry date (`PRF-005`). Everything else is free.
`light` keeps to the core.

### How it is enforced

- **One entry point:** `scripts/check <occasion>` in the project runs the checks in
  order, stops at the first failure, and fails when a check selected nothing (`VER-045`).
  An agent builds it once per project from the language guides (RM-69 can bring it along).
- **The matrix comes from the standards:** a new command of `standards.py` prints the
  checks for an occasion, so that no project copies the matrix. It runs none of them,
  because the tool never runs content of a repository.
- **Push:** a `pre-push` hook in the repository calls the entry point. Git does not
  activate such a hook by itself; each clone needs `core.hooksPath` once. A hook can be
  bypassed with `--no-verify`, so it is a help and not a lock.
- **Merge:** the merge happens on the host, where no local hook runs. The entry point
  writes a proof that names the tree of the commit, the occasion, and each result. The
  agent merges only with a proof for exactly this state (`GIT-075`). A project that wants
  a lock can report the result as a commit status and require that status in the branch
  protection; this needs no GitHub Actions.
- **After the merge:** if the merged tree equals the checked one, the proof still holds
  (`VER-005`). If the target had moved, the checks of the occasion run again (`GIT-025`).
- **Release:** `release-tag` (RM-38) refuses the tag without a passed proof of the
  release for the same tree. This is the strongest point, because every release passes it.

A proof shows what ran. It does not protect against someone who forges it.

### What changes

New rules in the verification standard own the occasions and the matrix; `VER-017`,
`VER-018`, and `VER-020` refer to them. The settings schema gains `[checks]`, and
`standards.py` gains one command and one check in `release-tag`. This needs new versions
of the affected specifications. As products must act on it, it is a major release, unless
the rules start as recommendations.

## Decision

The owner asked on 2026-12-27 for a matrix per branch that a project can configure,
simplify, and bypass. On 2026-12-28 the owner decided that the small core stays
mandatory: switching a part of it off for good needs a time-limited exception
(`PRF-005`), and everything else is free. The release is open.

## Open questions

- Where is the proof kept, so that `release-tag` finds it in another clone? Candidates:
  git notes, or a second run in the clone that sets the tag.
- Do the rules start as recommendations in a minor release?
- Which project is the first trial, and how long do `push` and `merge` take there? A slow
  `push` check will be bypassed.
