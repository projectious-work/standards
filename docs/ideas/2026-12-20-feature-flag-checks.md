---
title: Overdue feature flags are reported and release flags start off
status: adopted
recorded: 2026-12-20
source: owner, standards session
roadmap: RM-9
---

## Problem or opportunity

The architecture standard has rules for feature flags (`ARC-038` to
`ARC-041`): a release flag for new user-visible features, a registry in
`flags.toml`, tests in both states, and removal by the `remove-by` date. Two
gaps remain:

- **Nothing checks the cleanup.** `standards.py check` does not read
  `flags.toml`. A flag past its date stays unnoticed, and with it the code
  path it disables. Each forgotten flag adds a state that tests must cover
  and that people and agents must understand.
- **No rule sets the state a flag starts in.** `ARC-038` implies that a
  release flag hides a feature until its release, but no rule says that it is
  off by default, or what happens when its value is missing or unreadable.

## Proposal

### 1. Check the flag registry

`standards.py check` and `sync --check` read `flags.toml` when it exists and
report:

- a missing or invalid field of `ARC-039`;
- a name listed twice;
- a `release` or `experiment` flag without `remove-by`; and
- a flag whose `remove-by` date has passed, with the fix: remove the flag and
  the code path it disables, or set a new date in a reviewed change.

A repository without `flags.toml` sees no change. The tool reads the registry
only, not the code: whether code reads an unlisted flag, or still contains a
removed one, stays with the repository's own tools and review. This keeps the
tool free of language parsers.

### 2. Safe default state

A new rule in the architecture standard:

- A release flag is off by default in production and is switched on
  deliberately.
- A release or experiment flag whose value is missing, unknown, or unreadable
  counts as off, and the application logs it.
- An operational flag has no common safe state: for a kill switch, off can be
  the dangerous one. Its registry entry names its default.

## Open questions

- Is an overdue flag an error or a warning? An error fails the check on a day
  when nobody changed anything; a warning is easily ignored. One option is a
  warning in `check` and an error in the release check.
- How long may `remove-by` lie in the future, and how often may it be
  extended?
- What does a registry entry for an operational flag look like: a new
  required field `default`, or an optional one for all kinds? A new required
  field breaks existing registries.
- What is the exact format of `flags.toml`? `ARC-039` names the fields, but
  no schema exists yet, so existing registries may differ.
