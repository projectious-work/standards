# standards-adherence: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v18`. Roadmap item RM-72, second part; idea
`docs/ideas/2026-12-27-measured-adherence.md`. The first part is `standards-test-tasks@v1`.

## Goal

A project sees whether the standards arrive in its daily work: which skills are used, which are missed and why, which
rules are broken and who notices it, and what is switched off.

## Scope and non-goals

In scope: the records, the request in `AGENTS.md`, the look back, the report, and the step in the learning run.

- No hook of an agent program and no reading of sessions by the tool. A learning run reads sessions.
- No number for the rules that hold at the first run. A check program sees that a rule is broken, not how often an agent
  followed it. The place `check` counts the breaks.
- No comparison between projects and no central collection.
- No threshold and no gate.

## Success criteria

- One real project records for four weeks, and at least half of its changes have records.
- From these numbers follows at least one proposal, for example a better description of a skill.
- If neither happens, the request is removed again.

## Assumptions and dependencies

- An agent follows the request often enough for a trend. The first test in the standards repository says little about it,
  because agents open the standards themselves there.
- The message of a squash commit can be set when it is merged.
- The module `checks` of `standards-check-matrix@v1` (RM-70) is built first. Its proof is in the history of projects that
  use it.

## Decisions and alternatives

- **Records stand in the message of the merge commit,** like the proof of the checks. They reach every clone, need no
  file, cause no conflict between branches, and belong to one change.
  - One file for each session in the repository, written by a command: rejected. Every branch would carry one more file, a
    cloud session loses it without a commit, and the tool would need a clock and a random name (`STA-004`).
  - A hook of the agent program: rejected for now. It needs trust in the hooks of a project, and not every program names an
    event for skills.
- **One request in the `AGENTS.md` block, only where recording is on.** It reaches an agent that loads no skill, which is
  the case that matters most. A sentence in each skill: rejected, it would reach only agents that found the skill, and it
  would change every generated skill.
- **The request is data of the bundle.** A bundle of another organisation has other rules, or none.
- **Lines that are not readable are reported without their text.** They can hold anything that somebody wrote.
- **Off by default.** A public project would show how it works without having decided so.
- **Fixed causes instead of free text.** They can be counted, and they cannot give away a task or a person.
- **`left-out` comes before `description`.** Who saw the skill and decided against it was not misled by its text.
- **The command reads the first-parent line.** One squash commit is one change. Commits of a merged branch are not
  counted apart.
- **Exceptions are listed with their last day, not with their age.** `standards.toml` holds no start, and the history of the
  file would be slow to read.
- **The same command for everything.** Skills, rules, skipped checks, and exceptions answer one question together. Four
  commands: rejected.

## Risks

| Risk | Level | Response |
|---|---|---|
| Agents forget the lines | high | The report names the changes without records and never says "unused" without this number |
| Skills are loaded only for the number | medium | No target and no gate (`AUS-045`) |
| The look back finds everything in order, because the agent judges itself | medium | Skills are named before the comparison; the test tasks and the learning run look from outside |
| Records show weaknesses of a public project | low | Off by default; only names of skills and rules |
| The request lengthens the text that is always loaded | low | At most 60 words, only while recording is on |

## Open points

| Point | Who decides | By when |
|---|---|---|
| Which project tries the records for four weeks? | owner | four weeks after the release |

## Release and rollback

The setting is optional, so nobody has to act, and the release can be a minor one. To go back, a project removes the
table and runs `sync`. Records in the history stay and do no harm.

## Trace: architecture requirements to feature requirements

| Source | STH |
|---|---|
| `STA-004` | `STH-013` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-053` | `STH-015`, security section |
| `STA-081` | `STH-001`, `STH-002` |
| `STA-082` | `STH-008` to `STH-013` |
| `STS-056` (concept) | `STH-001` to `STH-013` |
