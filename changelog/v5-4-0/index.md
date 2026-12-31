# v5.4.0

> Minor release: closer checks for the code of all languages, guides for YAML and Markdown, and a smaller set of skills, because a trial showed no benefit of s-profiling.


Minor release: closer checks for the code of all languages, guides for YAML and Markdown, and
a smaller set of skills, because a trial showed no benefit of `s-profiling`. Everything new is
a recommendation for existing projects. There is nothing to migrate.

## Added

- Closer checks in eleven language guides, as recommendations and starting values. Limits on
  nesting and branches: `LNG-TS-024`, `LNG-GO-021`, `LNG-RS-021`, `LNG-C-026`,
  `LNG-CPP-024`. Bans of avoided libraries: `LNG-TS-025`, `LNG-GO-022`, `LNG-RS-022`. Time
  zones: `LNG-TS-026`, `LNG-SQL-016`. Checks of rules that only the review checked before:
  `LNG-TS-027`, `LNG-GO-023`, `LNG-WEB-017`, `LNG-SH-017`, `LNG-TF-019`, `LNG-ANS-017`.
  `LNG-SQL-015` and `LNG-SQL-017`: squawk checks PostgreSQL migrations. `LNG-DKR-018` names
  what hadolint does not find. Roadmap: RM-76.
- Language guides for YAML (`yaml`, `LNG-YML`), with workflows of GitHub Actions, and for
  Markdown (`markdown`, `LNG-MD`). Roadmap: RM-76.
- Four more test tasks: a renamed database column, a tool of an MCP server, a sign-up form, and
  work that a colleague takes over. The task about the key of a service asks for three more things.
  `scripts/trials` runs all trials with agents by one command, and
  `docs/guides/adherence-trial.md` says how a project tries the records for four weeks. Projects do
  not receive any of this. Roadmap: RM-74.
- Six architecture briefs with expected results in the same suite: they show whether the advice of
  `s-architecture-decision` gets better or worse, and a unit test shows without an agent when a
  change to the ratings turns the advice around. Projects do not receive them. Roadmap: RM-78.
- The checks of this repository look at licences and known vulnerabilities of all packages that
  the project templates lock, and `scripts/macos-test.sh` tries the templates on a Mac. Projects
  do not receive either. Roadmap: RM-77.

## Changed

- The starting sets of the linters are larger: `LNG-GO-005`, `LNG-C-006`,
  `LNG-WEB-005`, `LNG-SH-005`, `LNG-TF-006`; `LNG-RS-016`, `LNG-CPP-020`, and `LNG-ZIG-007` name a
  check. A committed configuration stays as it is (`LNG-008`). The templates for
  TypeScript, Go, Rust, C, C++, Zig, and HTML with CSS have these settings; existing
  projects should copy them (`LNG-018`). Roadmap: RM-76.
- `LNG-007`: YAML and Markdown files that are no product of the repository need no declared
  language. Roadmap: RM-76.
- `s-project-checks` is shorter: it keeps how to choose the rules, the list of how each rule
  is read and what the check cannot see, the order of the means, and the look at the first
  findings. `VER-061` now says that a violation is never listed as a mistake of the check.
  Roadmap: RM-75.
- `ARC-082`: the measurement covers waiting as well as processor time. Roadmap: RM-75.
- `scripts/check.sh` in the templates for C and C++ tells clang-tidy where the system headers
  of macOS are; existing projects that run on a Mac should copy the lines with `SDKROOT`
  (`LNG-018`). Roadmap: RM-77.
- The READMEs of the templates for TypeScript and for HTML with CSS name the pnpm that works on
  macOS: pnpm 10 before 10.34.5 cannot switch to the version of `package.json` there.
  Roadmap: RM-77.
- `scripts/trials` and `scripts/macos-test.sh` write their results to `tmp/` of the clone. Results
  in an older folder `trial-results/` do not count any more. Roadmap: RM-77.

## Removed

- Skill `s-profiling` with `ARC-084` to `ARC-090`, and `VER-057`, `VER-059`, and `VER-060`:
  in a trial, agents reached the same results without them, in less time. `ARC-082`,
  `ARC-083`, and the profilers in the language guides stay. Roadmap: RM-75.


[GitHub release v5.4.0](https://github.com/projectious-work/standards/releases/tag/v5.4.0)


---
Source: https://projectious-work.github.io/standards/changelog/v5-4-0/index.md
