# v5.5.0

> Minor release: a review shows which tests and checks a change touches, a change cannot switch off a check for itself, and a repository can let agents merge small fixes without asking.


Minor release: a review shows which tests and checks a change touches, a change cannot switch off a
check for itself, and a repository can let agents merge small fixes without asking. There is nothing
to migrate; a project made from the TypeScript template should update `minimatch`.

## Added

- `change-review` also lists the tests and checks that a change touches: removed, skipped, or
  changed tests, fewer assertions, changed settings of a check, and new comments that silence a
  finding, in all 15 languages with a guide. The review answers each place, and `--check` fails
  without an answer. What to look for stands in the new file `safeguards.toml` (`VER-048`,
  `GIT-076`). A record made with an older release has to be made again if the change has a place.
  Roadmap: RM-79.
- `check-plan --base <ref>`: a check that the target branch asks for stays due in the change that
  switches it off. An entry point of your own (`VER-067`) should pass the option; the project
  templates do. An accepted proof now shows what it was compared with, in one more line at the
  end, and a name with two meanings after `--commit` is refused. Roadmap: RM-79.
- `VER-072`: the test of a fix should be shown to fail without the fix. `ARC-091`: a change should
  remove what it makes unused. `REF-016` names one more smell, code made for one test.
  To make room, the briefing on verification no longer mentions property-based tests; their rules
  are the same. Roadmap: RM-80.
- `GIT-079`: the class `small-fix` for `approval.pre_approved`. A repository that lists it lets an
  agent merge the correction of one defect without asking, with a test that fails without the fix
  and at most 50 changed lines outside tests and documentation. Features, changed behavior,
  dependencies, and accepted risks stay outside. Nothing changes for a repository that does not
  list the class. Roadmap: RM-81.
- The checks of this repository run Ruff on the Python code of the tool, with `ruff.toml`. Projects do
  not receive it.

## Changed

- Template for TypeScript: `minimatch` 11.0.25 in the lockfile, without the waiting time (`SSC-031`).
  A project that was made from the template should update it: `pnpm update minimatch`, with the list
  `minimumReleaseAgeExclude` of the template in `pnpm-workspace.yaml` until 2027-01-01.

## Security

- `minimatch` 11.0.0 to 11.0.24, a part of the linter in the TypeScript template, needs very long for
  a hostile file pattern (GHSA-p9q2-3w37-w9wr, moderate). The template never passes it patterns
  from outside.


[GitHub release v5.5.0](https://github.com/projectious-work/standards/releases/tag/v5.5.0)


---
Source: https://projectious-work.github.io/standards/changelog/v5-5-0/index.md
