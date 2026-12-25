# RM-44 Learning run over finished work

## 2026-12-24 Implementation

- **Scope:** the section `Learning run` in the agent use standard, the generated skill
  `s-learn`, and `ABL-053`.
- **The run only proposes:** an agent that changes its own rules could spread one
  mistake or a planted instruction to all later sessions.
- **Access:** the run reads only what the person who started it may read, and the
  report does not reach a wider group.
- **Order of the proposals:** code and checks first, notes last (`ABL-026`).
- **Not tried yet:** the procedure has not been used on real sessions.

## 2026-12-25 First run on real sessions

- **Scope:** eight finished sessions of this repository and their pull requests. The
  report is not in this repository, because the sessions are not public (`AUS-033`).
- **Result:** the procedure found recurring causes, but it left seven questions open.
  The rules now answer them:
  - A saved transcript does not fit into the context, and a search for
    errors mostly hits source text and expected failures: `AUS-041`.
  - The most expensive finds were waits for a person, which no item of the list
    covered: `AUS-035`.
  - One broken target branch stopped several sessions and looked like several
    mistakes: `AUS-036`.
  - Some causes were already fixed, or a check already reported them cheaply. Some
    need a permission instead of code: `AUS-037`.
  - No rule said where the report is kept, so the next run could not do `AUS-040`:
    `AUS-042`.
  - A public repository is the wrong place for a report on private sessions:
    `AUS-033`.
  - Running sessions change while they are read: `AUS-034`.
- **Limit:** one run by one agent. `AUS-040` can only be tried in a second run.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-44, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
