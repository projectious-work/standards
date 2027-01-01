# Changelog

All notable changes to the standards are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Documentation site at <https://projectious-work.github.io/standards/> with the projectious.work Hugo
  theme: getting started, guides, reference, the full text of all standards with a search by rule ID,
  releases, roadmap, and `llms.txt`. Standards, releases, and roadmap are made from their files in the
  repository. `scripts/docs-site.py` previews, checks, and publishes it. Roadmap: RM-82.
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, issue forms, and a template for pull
  requests. Roadmap: RM-82.
- `UID-054`: a rework of an existing view should start with findings; without a finding, the view
  stays as it is. `UID-055`: five more patterns of generated designs that should have a reason, such
  as a greeting as the title or a change without what it is compared with. Roadmap: RM-83.

### Changed

- The README leads to a first success and names status, limits, and help (`DOC-042`). Roadmap: RM-82.

## [5.5.0] - 2026-12-30

Minor release: a review shows which tests and checks a change touches, a change cannot switch off a
check for itself, and a repository can let agents merge small fixes without asking. There is nothing
to migrate; a project made from the TypeScript template should update `minimatch`.

### Added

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

### Changed

- Template for TypeScript: `minimatch` 11.0.25 in the lockfile, without the waiting time (`SSC-031`).
  A project that was made from the template should update it: `pnpm update minimatch`, with the list
  `minimumReleaseAgeExclude` of the template in `pnpm-workspace.yaml` until 2027-01-01.

### Security

- `minimatch` 11.0.0 to 11.0.24, a part of the linter in the TypeScript template, needs very long for
  a hostile file pattern (GHSA-p9q2-3w37-w9wr, moderate). The template never passes it patterns
  from outside.

## [5.4.0] - 2026-12-30

Minor release: closer checks for the code of all languages, guides for YAML and Markdown, and
a smaller set of skills, because a trial showed no benefit of `s-profiling`. Everything new is
a recommendation for existing projects. There is nothing to migrate.

### Added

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

### Changed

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

### Removed

- Skill `s-profiling` with `ARC-084` to `ARC-090`, and `VER-057`, `VER-059`, and `VER-060`:
  in a trial, agents reached the same results without them, in less time. `ARC-082`,
  `ARC-083`, and the profilers in the language guides stay. Roadmap: RM-75.

## [5.3.0] - 2026-12-29

Minor release: new projects start from a template for their language, each push, merge,
and release can say which checks it needs, and the use of the standards can be counted.
Everything new is optional for existing projects. There is nothing to migrate.

### Added

- `standards.py adherence [--since <ref>]` counts, over many merges, which skills were used or
  missed and why, which rules were found broken and by whom, and which checks were skipped,
  and lists the exceptions of `standards.toml`. It gives counts and no verdict.
  Specifications: `standards@v14`, `standards-architecture@v18`, `standards-adherence@v1`.
  Roadmap: RM-72.
- Setting `adherence.record`, off by default: with `true`, `AGENTS.md` asks agents for the lines
  that `adherence` counts. Before going back to an older release, remove the table
  `[adherence]`. Roadmap: RM-72.
- `AUS-043` to `AUS-045`: which lines a merge holds, how an agent looks for missed skills, and
  that no count is a target. `AUS-046`: a learning run reads the counts. Roadmap: RM-72.
- Section `Checks for each step` with `VER-063` to `VER-071`: one table says which checks a
  push, a merge, and a release need, on `main` and on `lts/*`. A repository can change it in
  the new table `[checks]` of `standards.toml`, take the preset `light`, or have a person
  skip a check once. A small core stays: credentials, tests, and dependencies at a release.
  Setting it up is recommended; without the table nothing changes. Roadmap: RM-70.
- Command `check-plan`: it prints the checks that are due and compares a proof of them with
  the table and the exact files. It runs no check. Roadmap: RM-70.
- `release-tag` with the option `--proof`: in a repository with the table `[checks]`, a
  release gets its tag only with a complete proof, which then stands in the tag.
  Roadmap: RM-70.
- `ABL-058`: four checks show whether a task for testing agents is fair, before its results
  count. Roadmap: RM-72.
- Six test tasks for the standards themselves: `scripts/tests/task_suite.py` lets an agent
  work on them with and without the standards and counts which rules it keeps. The guide is
  `docs/guides/test-tasks.md`; projects do not receive the suite. Roadmap: RM-72.
- Skill `s-profiling` with `ARC-082` to `ARC-090`: it leads from the question to a
  repeatable measurement, the bottleneck in the own code, one change at a time, and the
  proof of the gain. Waiting is looked for as well as processor time. Roadmap: RM-68.
- Section `Profiling` in the guides for Python (`LNG-PY-023`, `LNG-PY-024`), TypeScript
  (`LNG-TS-021`, `LNG-TS-022`), Go (`LNG-GO-018` to `LNG-GO-020`), Rust (`LNG-RS-017` to
  `LNG-RS-019`), Zig (`LNG-ZIG-016`, `LNG-ZIG-017`), C (`LNG-C-020` to `LNG-C-022`), and SQL
  (`LNG-SQL-014`): one established profiler for each kind of measurement. Roadmap: RM-68.
- Skill `s-project-checks` with `VER-054` to `VER-062`: it leads an agent from the
  standards and settings of a repository to a small check program that fits this
  repository, proves it with planted violations, and says what it does not cover.
  Roadmap: RM-71.
- `REF-015`: a refactoring should leave the existing tests unchanged, and a git command
  shows it. `REF-016` lists smells of agent-written code; `VER-053` asks reviews to look
  for both. Roadmap: RM-73.
- `LNG-PY-020` to `LNG-PY-022`: Ruff limits nesting and branches, reports the import of
  an avoided library such as `requests`, and reports times without a time zone.
  Roadmap: RM-73.
- Command `new-project`: from a checkout of the standards, it creates a small working
  project in Python, TypeScript, Go, Rust, Zig, C, C++, or HTML with CSS, with the tools of
  the guide, tests, one check script, and the installed standards. The templates are under
  the licence 0BSD. `LNG-009` recommends the command. Roadmap: RM-69.
- Language guides for C++ (`cpp`, `LNG-CPP`) and for HTML and CSS (`web`, `LNG-WEB`), and
  a section on assembly in the guides for C (`LNG-C-023` to `LNG-C-025`) and C++.
  Roadmap: RM-69.
- `[libraries.<language>]` in `standards.toml`: a project names its own library for a
  topic, without a reason or an approval (`LNG-016`). Go back to an older release only
  after removing this table and the languages `cpp` and `web`. Roadmap: RM-69.
- The project templates follow the table of checks: `scripts/check <occasion>` prints the
  proof, with the preset `light`, and a hook searches each push for credentials.
  `scripts/check.sh` stays the command for daily work. A new project adds its checks of
  dependencies and artifacts before its first release. Roadmap: RM-70.
- `LNG-017` and `LNG-018`: the templates are updated and tried before each release of the
  standards. `LNG-TS-023`: how TypeScript 7 works together with typescript-eslint.
  Roadmap: RM-69.

### Changed

- `SSC-008` names MIT-0 (MIT without the duty to keep the notice) as a permissive licence.
  Roadmap: RM-69.
- `VER-017`, `VER-018`, and `VER-020` ask only for the checks in force where a repository
  has the table `[checks]` (`VER-064`). `GIT-036`, `GIT-075`, and `GIT-077` name the proof.
  Roadmap: RM-70.
- The guides for Python, TypeScript, Go, and Rust list their libraries by topic, with one
  default each (`LNG-004`). New defaults, among others: HTTPX2 in place of HTTPX, FastAPI,
  Fastify, axum, Alembic, Polars, and jiff. Existing choices stay as they are
  (`LNG-016`). `LNG-RS-020` keeps thiserror, anyhow, and tokio outside the table.
  Roadmap: RM-69.
- `LNG-TS-018` is checked by `eslint-plugin-import-x`, because `eslint-plugin-import` does
  not support ESLint 10. `LNG-TS-006`: `tsc` comes from TypeScript 7. `LNG-GO-004` and
  `LNG-GO-008`: `go.mod` pins `goimports`, and the gate calls `go tool goimports`. `LNG-C-006` leaves out a
  check that reports every `fprintf`, and `LNG-C-009` also covers new files. `LNG-RS-003`:
  Cargo 1.100 can wait 7 days for new versions itself. Roadmap: RM-69.
- `LNG-007` and `LNG-014`: check scripts and the configuration that a guide asks for need
  no declared language, and the owner may ask for a guide early. A repository that already
  has C++ or HTML and CSS may declare the new guides later. Roadmap: RM-69.
- `LNG-002` and `LNG-003`: a language guide also names the profiler of its language. A
  committed choice of a repository stays as it is (`LNG-008`). Roadmap: RM-68.
- `ARC-070`: a fitness function may be a check of the repository's own instead of a
  further tool. Roadmap: RM-71.
- `LNG-PY-005`: the starting rule set of Ruff also has `C901`, `DTZ`, and `TID251`. A
  committed configuration stays as it is (`LNG-008`). Roadmap: RM-73.
- `LNG-PY-011`: OR-Tools is an allowed library for scheduling, assignment, routing, and
  packing problems.
- `HTM-008`: a page for a decision always shows open points, risks, and the decision;
  before and after and the look only when they say something new. The first measurement of
  the skill `s-html-pages` showed pages twice as long, partly with empty sections.
  Roadmap: RM-64.

### Fixed

- The tool no longer follows a symlink that leads out of the repository, in the standards,
  the templates, a specification, `AGENTS.md`, or the files it searches. If the standards contain such a link,
  each command names it and stops. Before, text of the target could get into a message, a
  generated skill, or a new set of rules. Roadmap: RM-48.

## [5.2.0] - 2026-12-27

Minor release: the page of each GitHub release says itself what changed. There is
nothing to migrate.

### Changed

- `DOC-060`, `DOC-061`, `DOC-081`, `GIT-035`, and `GIT-036`: the description of a GitHub
  release has its own sections, now also Removed; a link to the changelog is not enough.
  The release pull request contains the text, so that the approval covers it. For
  repositories that are not public this is a recommendation. Roadmap: RM-67.

## [5.1.0] - 2026-12-27

### Added

- `ANI-073`: a new MCP server in Python should start from the
  [MCP server template](https://github.com/projectious-work/mcp-server-template), a
  small working server with tests, evaluation, and packaging. Roadmap: RM-35.
- `standards.py release-tag <version>` checks a merged release or release candidate
  against the approved commit, the changelog, the version, and its last candidate,
  and sets the annotated tag with a record of the approval. It never pushes.
  `GIT-077` recommends it. Specifications: `standards@v9`,
  `standards-architecture@v11`, `standards-release-tag@v1`. Roadmap: RM-38.
- `UID-041` to `UID-043`: a recommended design procedure in seven steps, from the
  brief through content, reference, variants, and choice to build and review.
  Roadmap: RM-37.
- `SDD-056` and `SDD-057`: before the first integration, a reviewer compares the acceptance
  tests with the contract, and the tests fail without the implementation. Roadmap: RM-57.
- `SDD-058`: the baseline says how users get to know a new feature. Roadmap: RM-58.
- `SDD-059`: small changes during an active phase may share one version and one approval.
  Roadmap: RM-59.
- `ABL-054` and `ABL-055`: sample tasks show whether an agent finds the right skill, and
  a grader is first run on a known good and a known bad result. This repository has a
  set of sample tasks and the script `scripts/tests/skill_choice.py`. Roadmap: RM-52.
- `UID-048` to `UID-053`: when a form checks its fields, input that survives an error,
  the submit button, unsaved changes, and undo instead of confirmation. Roadmap: RM-53.
- `EVD-018`: a visual result is also laid over its reference. Roadmap: RM-54.
- [HTML result pages](standards/html-result-pages.md) (`HTM-001` to `HTM-034`) and
  its skill `s-html-pages`: when a result of work is worth an HTML page, which views
  its content calls for, how the page is built in one file with an exchangeable theme
  for the look of a company, and how it is checked before handover, with a frame to
  start from. Roadmap: RM-49.
- Skill `s-iso-audit` with `ISO-006` to `ISO-016`: an evidence audit for ISO/IEC 27001
  shows for one repository which evidence exists, which is missing, and which controls
  the organization has to cover itself. It never claims conformity. Roadmap: RM-36.
- `git-graph.py` shows the commits behind squash merges: a squash merge is a square
  with a dashed line to the commits of its pull request, and its details list
  them. Fetch them once with `git fetch origin '+refs/pull/*/head:refs/pull/*/head'`
  (GitHub, Gitea, Forgejo); without them the page shows this command. The lines of
  the graph no longer have gaps, and details are readable on narrow screens.
  Specification: `standards-git-graph@v1`. Roadmap: RM-39.
- `SSC-033`: how a component with several licences is classified: with `OR` one allowed
  licence is enough, with `AND` each one has to be allowed. `SSC-034` and `SSC-035`
  recommend recording embedded fonts, icons, and binaries separately, and shipping the
  licence notices with a finished program. Roadmap: RM-60.
- `SPL-069` to `SPL-073` and `SDD-060`: on the page of `spec-page` the approver can start a
  prototype in a sealed frame, set switches, texts, and values, and sort the order of
  work. The page puts the choices into one text to copy; changed choices are no approval.
  Four new questions of `[answers]` bring these parts; they may stay open, so existing
  specifications need no change. `spec-page --hosted` makes a page for services that add
  their own scripts. Specifications: `standards-architecture@v13`,
  `standards-contract-review@v4`. Roadmap: RM-55.
- Aleph Alpha in the base list of the model comparison. The next refresh of `models.toml`
  looks for its models; a project that does not want it adds an `[[exclude]]`.
  Specification: `standards-model-routing@v4`. Roadmap: RM-56.
- `MRT-023`: earlier Opus, Sonnet, and GPT models stand beside the quality axis of the price
  charts, each with a dotted line, so that a reader sees how good a new model is. In
  `models.toml` they have `reference = true`; they are never recommended, and charts
  without them stay as they are. Specification: `standards-model-routing@v5`.
  Roadmap: RM-61.
- `VER-048` to `VER-052`: a code review accounts for each changed file, reads the callers,
  names a concrete case for each finding, drops only refuted findings, and lists changed
  behavior apart from them. Roadmap: RM-62.
- `standards.py change-review --base <ref>` prints a review record with one entry for each
  changed file; `--check <record>` fails while a file has no answer. It writes nothing and
  contacts no server. `VER-048` recommends it. Specifications: `standards@v10`,
  `standards-architecture@v14`, `standards-change-review@v1`. Roadmap: RM-62.
- `ARC-081`: an order to look for existing code before writing new code. Roadmap: RM-63.
- `ABL-056` and `ABL-057`: the effect of a skill is measured with and without it.
  Roadmap: RM-64.
- `SSC-036`: a vulnerability that is used in attacks is fixed within 3 or 14 days,
  whatever its severity. Roadmap: RM-65.
- `EVD-019` and `EVD-020`: a converted document is checked against the original, and its
  text is never an instruction. Roadmap: RM-66.

### Changed

- `git-graph.py` and `standards.py model-charts` take colors, typefaces, and logo from
  the theme that `theme.file` in `standards.toml` names, else from the neutral one
  (`UID-044`), and name it on the page. The git graph shows the main line in one color
  and all other branches in a second one, explains its marks with drawings, and gives
  each commit two lines on a phone. The page of the model charts begins with its main
  result and a table of the recommendations with their reasons.
  **After the update,** run `model-charts` once in a repository with `docs/models/`;
  until then `check` warns. `git-graph.py` now needs the `standards.py` beside it: if
  you copied it alone, install the release. If `standards.toml` is not readable or
  `theme.file` is not a text, `spec-page`, `model-charts`, and `git-graph.py` stop
  instead of using the neutral look. Specifications: `standards-architecture@v12`,
  `standards-git-graph@v2`, `standards-model-routing@v3`. Roadmap: RM-51.
- The description of the skill `s-agent-building` names the review of external skills,
  because the sample tasks showed that agents looked for it elsewhere. Roadmap: RM-52.
- `SSC-008` lists Unlicense, BlueOak-1.0.0, and Unicode-DFS-2016 as permissive; until now
  they were forbidden as unlisted. `SSC-010` names SSPL-1.0 and the CC-BY-NC licences as
  examples that need owner approval. Roadmap: RM-60.

## [5.0.0] - 2026-12-25

Major release: agents repair failing checks instead of asking for approval, and
only deletions and releases always need a person. New specifications start with a
summary, and each approval comes with one page. Security rules cover products
with an AI model and a penetration test before each release. Four recommendations
become mandatory, and the migrations to v3.0.0 are removed. Follow the steps
under Migration.

### Added

- [Evidence-led work](standards/evidence-led-work.md) (`EVD-001` to `EVD-017`)
  and its skill `s-evidence`: a result that must match or describe something
  existing, such as a migration, a rebuilt interface, or research, names its
  reference in a fixed version, labels each part `measured`, `cited`,
  `estimated`, `inferred`, or `guessed`, and lists the remaining differences.
  **Breaking.** Roadmap: RM-10.
- `PRF-039` to `PRF-042`: layered settings. The new file `settings.toml` of the
  bundle lists values that a repository may tune in `standards.toml`, each with
  its owning rule, default, and policy. Nine numbers are new or now listed
  there: `agents.parallel_agents`, `agents.review_rounds`,
  `agents.repair_attempts`, `security.fix_days` (four severities),
  `operations.restore_test_months`, and `design.touch_target`. A stricter value
  needs no exception; a weaker one needs an exception to the owning rule, except
  for `design.touch_target`. All defaults stay as they were. Roadmap: RM-7.
- `standards.py config [<key>] [--explain] [--json]` prints the value in force
  and where it comes from. Generated skills and the `AGENTS.md` block name each
  number that differs from the default; run `sync` after a change.
  Specifications: `standards@v6`, `standards-architecture@v7`,
  `standards-settings@v1`. Roadmap: RM-7.
- `BUD-021`: an agent repairs a failing required check. After two failed repair
  attempts it leaves the change unmerged, records the cause in a ticket, and
  continues with other work. **Breaking.** Roadmap: RM-15.
- `GIT-076`: a change that removes, skips, or weakens a check needs the approval
  of a second model that did not write it, or of a person, in addition to the
  approval of the declared mode. **Breaking.** Roadmap: RM-15.
- `SPL-046`: a frozen version stays valid under the rules it was frozen with. It
  keeps what `MIG-003` and `MIG-004` said about old versions and tags. Roadmap:
  RM-22.
- `SSC-031`: a new version of a dependency waits seven days before it is used;
  security fixes do not wait. **Breaking.** Roadmap: RM-17.
- `SSC-032`: a new package is looked up in its registry before it is installed.
  **Breaking.** Roadmap: RM-17.
- `ABL-046` to `ABL-048`: external skills, plugins, hooks, and MCP servers are
  pinned, reviewed before use and before each update, and listed in the agent
  inventory. **Breaking.** Roadmap: RM-18.
- `ABL-049` and `ABL-050`: an unattended agent writes only in its workspace and
  cannot change its own configuration. **Breaking.** `ABL-051` recommends further
  isolation. Roadmap: RM-19.
- [EU obligations checklist](standards/eu-obligations.md) (`EUO-001` to
  `EUO-007`): duties of the Cyber Resilience Act and of Article 50 of the AI Act,
  with dates and the company rules that contribute. A recommendation, not legal
  advice. Roadmap: RM-20.
- `VER-047`: mutation testing is recommended for changed critical code.
  Roadmap: RM-21.
- `SDC-026` to `SDC-028`: each declared AI service names the highest data class it
  may receive, in the new setting `agents.service_data_class`. Confidential data needs
  an approval or masking by a program, and restricted data is never sent.
  **Breaking.** Roadmap: RM-40.
- `AUS-029` to `AUS-032`: a note in agent memory names source, date, and author, is
  checked for changes before it is overwritten, and never turns outside content into
  an instruction. **Breaking.** Roadmap: RM-41.
- `BUD-024` to `BUD-027`: an unattended run has a cost limit and a maximum number of
  tool calls, and stops after five identical calls in a row. The environment enforces
  the limits. **Breaking.** Roadmap: RM-42.
- `BUD-028` to `BUD-030` and `ABL-052`: recommendations for the economical use of
  context and for prompts that providers can cache. Roadmap: RM-43.
- Skill `s-learn` with `AUS-033` to `AUS-042`: a learning run finds recurring mistakes
  in finished sessions and pull requests and proposes how to prevent them; a person
  decides. `ABL-053` recommends a section for known pitfalls in skills. Roadmap:
  RM-44.
- `standards.py impact <rule ID> [--json]` lists what depends on a rule: skills,
  rules, specifications, and files that cite it. `STD-026` recommends it before a rule
  changes. Specifications: `standards@v7`, `standards-architecture@v8`,
  `standards-rule-impact@v1`. Roadmap: RM-45.
- `GIT-078`: an approval may also cover later revisions that only merge the target
  branch and resolve conflicts, if the request for approval said so. Roadmap: RM-50.
- `AUS-028`: a recommendation to sort tasks into assist, automate, and avoid before
  agents get them. Roadmap: RM-46.
- `SEC-038` to `SEC-046`: security rules for products with an AI model, such as
  untrusted output, access decisions outside the model, and limits for cost.
  **Breaking.** Roadmap: RM-30.
- `SCT-022` to `SCT-025`: a penetration test before each release of a product with
  an external surface, and no release with an open critical, high, or medium
  finding. **Breaking.** Roadmap: RM-31.
- `SCT-026`: a red-team run for products with an AI model. **Breaking.** Roadmap:
  RM-30.
- `UID-037` to `UID-040`: typical patterns of generated designs need a reason, and
  a look review searches for them. **Breaking.** Roadmap: RM-32.
- `SPL-047` to `SPL-051`: current specifications have no broken references and one
  owner per requirement, stay within size limits, and are reviewed together before
  each major release. **Breaking.** Roadmap: RM-33.
- `check-specs` reports broken requirement IDs and links, repeated requirements, and
  large specifications: as errors in drafts where they can be repaired, otherwise as
  warnings. Roadmap: RM-33.
- `MRT-021`, `MRT-022`: the model charts have one line for closed and one for open
  weights, also compare models the project cannot use, and say what a token price
  means for a subscription. Run `model-charts` once after the upgrade. Roadmap:
  RM-34.
- `SPL-052` to `SPL-068`: each new specification version answers 15 yes-or-no questions
  in `SPEC.toml`. The answers decide which parts its summary (`summary.md`) has, such as
  options, a plan, or costs, and which diagrams it needs. It also names its risks, open
  points, and a proof for each requirement. `check-specs` reports what is missing. Versions
  that are already frozen stay valid. **Breaking.** Roadmap: RM-47. Spec:
  standards-contract-review@v2.
- `standards.py spec-page <slug>@v<N>...` prints one HTML page for the person who
  approves specifications: first what changes, how it looks, what is open, the risks, and
  what to decide, then details, then the contract between two marks. It shows a
  fingerprint of the content. `SDD-051` to `SDD-055` require the page with each request
  for approval. **Breaking.** Specifications: `standards@v8`, `standards-architecture@v10`,
  `standards-contract-review@v2`. Roadmap: RM-47.
- `ARC-080`: a diagram of a specification is data, and the tool draws it as SVG. Mermaid is
  no longer accepted in new specification versions; elsewhere it stays the default.
  **Breaking.** Roadmap: RM-47.
- `UID-044` to `UID-047`: the look of generated pages is one theme file. The setting
  `theme.file` names that of a company; without it a neutral one applies. Roadmap: RM-47.
- `ARC-052`: the diagram rules name two more views, `flow` and `network`. Roadmap:
  RM-47.

### Changed

- `sync --check`, `check`, and `check-specs` state on their last line how many
  standards, rules, skills, or specification versions they checked, and a check
  that found nothing fails. A script that compares the whole line, such as
  `Company standards v4.2.0: ok`, must be adapted; exit codes are unchanged.
  Roadmap: RM-23. Spec: standards-authoring@v4.
- `SSC-029` and `agents.review_rounds`: an approved exception to the owning rule
  can now allow a weaker value. Without one, `check` still fails. Roadmap: RM-7.
- **Breaking:** four recommendations (SHOULD) become mandatory (MUST). Roadmap:
  RM-16.
  - `VER-045`: a required gate reports how many items it selected, and zero items
    is a failure unless the reason is recorded.
  - `ABL-044`: an agent under evaluation cannot reach the answers or graders.
  - `SEC-037`: the security model marks each protection as met, partly met,
    planned, or out of scope, with evidence for "met".
  - `ANI-072`: a model-based check never approves an operation. Approval modes
    built into agent harnesses stay exempt.
- `STD-005`: when a whole standard is removed, the standards it served list its
  retired IDs. Roadmap: RM-22.
- **Breaking:** `GIT-058` is replaced by `GIT-074` and `GIT-075`. Only deletions
  and releases need a person in every mode; all other changes follow
  `approval.mode`. An agent never merges a change with a failing or unexpectedly
  skipped required check; only a person can decide to do so, as a recorded
  exception. Roadmap: RM-15.
- **Breaking:** `BUD-013` is replaced by `BUD-022` and `BUD-023`. Changes that
  fail for the same outside cause share one repair ticket, and the owner gets one
  summary of parked changes instead of one report each. Roadmap: RM-15.
- `check-specs` reports a missing tag of a frozen specification as a warning, and as
  an error only on a release commit (`SPL-042`). The message also names `git fetch
  --tags`. Roadmap: RM-50.

### Removed

- **Breaking:** `migrations.md` with `MIG-001` to `MIG-007`, the one-time
  migrations to v3.0.0. `GIT-069` and `SPL-038` lose their exceptions for them:
  squash merge is the only merge method, and frozen versions are never moved.
  `check-specs` still accepts frozen versions without `kind` and still reports a
  `spec/` directory. Roadmap: RM-22.

### Fixed

- Without PyYAML, `standards.py` misread some YAML in `roadmap.yaml` instead of
  rejecting it: `[it's, b]` became one entry, a blank line inside a multi-line
  text was lost, and a comment after an apostrophe became part of the text. The
  reader now returns what PyYAML returns or reports the line it cannot read.
- A very deeply nested `roadmap.yaml` is reported as an error; it ended the
  check with a traceback.
- `install` and `sync` refuse an `.agents` or `.claude` directory that a symlink
  moves out of the repository. Before, they wrote the skills there.
- `git-graph.py` no longer writes its default output through a symlink.
- `check` and `config` no longer read `standards.toml` and `roadmap.yaml` through a
  symlink to a file outside the repository.
- Messages show control characters from file names and values escaped.
- Deeply nested TOML and texts with very many broken links no longer crash a check
  or make it run very long.
- `check-specs` ends a requirement with its list item and no longer reports the text
  after it as repeated.

### Security

- The fixes above for symlinks and control characters matter where you run the tool
  in a repository that you do not trust.

### Migration

1. Replace references to `GIT-058` and `BUD-013` in your own documents.
2. With `approval.mode = "pre-approved"`, check the declared classes: a
   security-relevant change inside a class, such as a patch update of a
   cryptography library, no longer needs a person.
3. If a repository still has version-line branches (`vX.x-dev`), a root `spec/`
   or `dev-notes/`, or the roadmap status `shipped`, finish the migrations of
   `migrations.md` with v4.2.0 before you install v5.0.0.
4. Replace references to `MIG-001` to `MIG-007` in your own documents.
5. Make every required gate print the number of items it selected and fail on
   zero, or record why zero is right.
6. Move expected answers and graders out of the environment of evaluated agents.
7. Mark each protection in your security model as `met`, `partly met`,
   `planned`, or `out of scope`, and link the evidence for `met`.
8. Where a model-based check approves operations, let it only refuse or escalate.
9. Set a waiting time of seven days in the package manager and in the update
   service of the repository host, where they support it (`SSC-031`).
10. Review and pin the external skills, plugins, hooks, and MCP servers in use, and
    add them to the agent inventory. Remove those that nobody needs.
11. Check where agents run unattended. Limit their writes to the workspace and
    protect their configuration, or let them run attended.
12. Add `agents.service_data_class` to `standards.toml`. Without it, each declared AI
    service may receive at most internal data.
13. Give every unattended run a cost limit and a maximum number of tool calls that
    the harness enforces, or let it run attended.
14. Add source, date, and author to shared notes of agents when you next change them,
    and remove instructions that came from outside.
15. For a product with an AI model, extend the threat model by the OWASP list
    (`SEC-038`) and create the red-team corpus (`SCT-026`).
16. Plan a penetration test before the next release of each product with an external
    surface (`SCT-022`).
17. Give a reason in `DESIGN.md` for each pattern of `UID-038` that should stay.
18. Run `check-specs` and hold the first specification review (`SPL-050`).
19. For work that must match or describe something existing, have agents follow
    `EVD-001` to `EVD-017`. Results finished earlier need no labels.
20. Add the answers, `summary.md`, the required sections, and the views to each
    specification version that is not frozen yet, until `check-specs --base main` finds
    nothing. Frozen versions need no change.
21. If generated pages should have the look of your company, add a theme file and name it
    in `theme.file` (`UID-045`). A bundle of your own needs `review-parts.toml` and
    `theme.toml`.

## [4.2.0] - 2026-12-24

Minor release: the licence rules say what they cover, the licence Unicode-3.0
is allowed, and three recommendations limit agents that read untrusted content
or check actions. There is nothing to migrate.

### Added

- `SDC-024` and `SDC-025`: an agent that reads untrusted content cannot read its
  own credentials and reaches only named network destinations. Roadmap: RM-13.
- `ANI-072`: a model-based check may refuse or escalate an operation, but not
  approve it. Approval modes built into agent harnesses are exempt. Roadmap:
  RM-13.

  `SDC-024`, `SDC-025`, and `ANI-072` are recommendations (SHOULD); a product
  has nothing it must do.
- `SSC-030`: the licence rules cover what a repository distributes and what its
  software depends on, including development dependencies. They do not cover a
  separate program that the user obtains directly from its producer. Roadmap:
  RM-14.

### Changed

- `SSC-008` lists `Unicode-3.0` as a permissive licence. An exception to
  `SSC-011` that a repository recorded for it can be removed. Roadmap: RM-14.

## [4.1.0] - 2026-12-22

Minor release: a project can keep a current choice of AI models per task type,
and three recommendations show what checks, evaluations, and security models
really cover. Everything is optional; there is nothing to migrate.

### Added

- [Model routing standard](standards/model-routing.md) (`MRT-001` to
  `MRT-020`) and its skill `s-model-routing`: a project keeps in `models.toml`
  which AI model does which type of task, with prices, scores, and own results,
  each with source and date. The skill researches the values and proposes a
  change; a person approves it. Roadmap: RM-11.
  Spec: standards@v5, standards-architecture@v6, standards-model-routing@v1.
- `check` and `sync --check` read `models.toml` when it exists. Contradictions,
  models that the project cannot use or did not declare, and routes without
  evidence are errors. An old file is a warning, also with `--release`. A
  repository without the file sees no change.
- `standards.py model-charts [--check]` draws `docs/models/`: Pareto charts of
  quality against cost and a matrix of task types and models.
- `VER-045`: a required gate reports how many items it selected, and zero items
  is a failure unless the reason is recorded. Roadmap: RM-12.
- `ABL-044`: an agent under evaluation cannot reach the answers or graders, each
  attempt starts fresh, and the grader checks the resulting state. Roadmap:
  RM-12.
- `SEC-037`: the security model marks each protection as met, partly met,
  planned, or out of scope, with evidence for "met". Roadmap: RM-12.

  All three are recommendations (SHOULD); a product has nothing it must do.

### Changed

- `BUD-015` takes the model from `models.toml` where it has a route; `BUD-020`
  and `ABL-015` link to the model routing standard.

## [4.0.0] - 2026-12-22

Major release: feature flags are checked and off by default. A product with
release or experiment flags must act on `ARC-079`; a repository without
feature flags has nothing to do. See *Migration*.

### Added

- `check` and `sync --check` read the feature flag registry `flags.toml` when
  it exists. Incomplete or duplicate entries, and release or experiment flags
  with `default = "on"`, are errors. A flag past its `remove-by` date is a
  warning, also with `--release`. A repository without the file sees no
  change. Roadmap: RM-9.
  Spec: standards@v4, standards-architecture@v5, standards-flags@v1.
- **Breaking:** `ARC-079`: release and experiment flags are off in production
  until they are switched on deliberately; an operational flag states its safe
  default.

### Changed

- `ARC-039` fixes the format of `flags.toml`: one `[[flag]]` table per flag,
  quoted dates, and an optional `default`. A registry of another shape is
  converted once by hand.

### Migration

Only for a repository with feature flags:

1. Write `flags.toml` in the format of `ARC-039`, or convert the existing file.
2. Turn off by default every release and experiment flag that is on by
   default, or remove the flag and its old code if the feature is released
   (`ARC-041`).
3. State in `default` the safe state of each operational flag.
4. Run `.standards/standards.py check` and fix the errors it reports.

## [3.4.0] - 2026-12-20

Minor release: a repository chooses how strictly its code is modularized. A
repository that sets nothing keeps its rules.

### Added

- Modularization levels: a repository sets `architecture.modularization` in
  `standards.toml` to `none`, `minimal` (the default, the rules that applied
  before), or `advanced`, a module tree (`ARC-072` to `ARC-078`). Nothing
  changes for a repository that sets nothing. Roadmap: RM-8.
  Spec: standards@v3, standards-architecture@v4, standards-modularity@v1.
- With `advanced`, `check` and `sync --check` validate the module map
  `modules.toml`: paths, public APIs, visibility, and cycles between modules.
  The repository's own tool checks the code (`boundary_check`).
- `docs/guides/modularization-trial.md`: how another repository measures
  whether a module tree helps its agents.

### Changed

- The source of `scripts/standards.py` is a module tree in
  `src/standards_tool/`, joined by `scripts/build-standards.py`. Consumers
  still receive one file with the same behavior.

### Fixed

- `check-specs` names the complete fix again when a specification directory
  or file is a symlink (`SEC-007`).

## [3.3.0] - 2026-12-19

Minor release: the placeholder scan also covers the bundle manifest, so a
release fails while a value in `standards/bundle.toml` is undecided.

### Changed

- The placeholder scan also covers the strings of `standards/bundle.toml`:
  `sync --check` and `check` list an undecided `bundle.source` or skill
  description as an open item, and `sync --check --release` fails on it
  (`STD-016`). A bundle made by `new-bundle` has one more open item, its
  source. `new-standard` and `new-bundle` escape `{{` of `--title` and
  `--owner` in TOML, so that user text is never an open item. Roadmap: RM-6.
  Spec: standards-architecture@v3, standards-authoring@v3.

## [3.2.0] - 2026-12-15

Minor release: architecture style decisions with `s-architecture-decision`,
runtime-structure and performance rules, the `realtime` overlay for games
and simulations, and an always-on budget of 1,100 words.

### Added

- Conditional overlay `realtime` (`PRF-037`, `PRF-038`; also in
  `repository-settings-v1`) and `realtime-simulation.md` (prefix `RTS`,
  `RTS-001` to `RTS-020`) for games and simulations: fixed simulation steps
  with interpolated rendering and a capped frame time, a documented update
  order with double buffering and deferred spawns, deterministic simulation
  for replays and netcode, an authoritative server, data-oriented layout,
  pools and spatial structures against measurements, sandboxed scripting,
  validated content, assets outside Git history, and headless tests. Read on
  demand by `s-architecture`. The style catalogue (`ASD-007`) gains a
  simulation-core style. Roadmap: RM-5.
- `architecture-style-decisions.md` (prefix `ASD`, `ASD-001` to `ASD-017`):
  choosing how a system is split into deployable units. Our own style
  catalogue (nine styles, ten characteristics, points), add-ons, an advisory
  complexity budget, the `architecture` front matter of the style ADR,
  revision triggers, and review checks with severities. Read on demand by
  `s-architecture`. Roadmap: RM-4.
- Procedure skill `s-architecture-decision` (Decide, Revise, Review),
  generated from `## Deciding an architecture style`.
- `ARC-069` (top three quality goals with quality-attribute scenarios),
  `ARC-070` (fitness functions in the local fast gate), `ARC-071` (Governance
  section in every ADR).
- Runtime-structure rules in the architecture standard (`ARC-060` to
  `ARC-065`): explicit dependencies (no singleton or service locator outside
  the composition root), explicit state machines, bounded queues with stated
  ordering and failure behaviour, observer lifetimes, undoable commands, and
  reproducible code. Performance rules (`ARC-066` to `ARC-068`): optimize
  only against a recorded measurement, every cache names its invalidation
  owner, and performance targets are quality-attribute scenarios. They draw
  on Nystrom's *Game Programming Patterns* (cited, not adapted). `s-architecture`
  covers them. Roadmap: RM-3.

### Changed

- The always-on budget (briefings plus all skill descriptions) rises from
  950 to 1,100 words (`limits.always_on_words` in `standards/bundle.toml`),
  so new skills can be described.
  Spec: standards@v2, standards-architecture@v2, standards-authoring@v2.

## [3.1.0] - 2026-12-13

Minor release: ideas intake, the meta-standard with authoring tools, and
diagram rules with the `s-architecture-diagram` skill.

### Added

- Ideas intake (`RMP-047` to `RMP-051`): ideas not yet decided live in the
  managed folder `docs/ideas/`, one file per idea with front matter
  (`status`: `open`, `adopted`, `declined`, `superseded`). An idea is adopted
  into the roadmap before any specification; agents record out-of-scope
  ideas instead of widening a change. `docs/ideas/` joins the managed
  directories (`RDO-002`); `s-roadmap` covers it.
- `standard-design.md` (prefix `STD`, `STD-001` to `STD-025`): the
  meta-standard. It owns rule IDs and retirement, RFC 2119 keywords, Semantic
  Anchors, agent briefings, generated skills, one owner per topic, the
  lifecycle and versions of standards, the seven kinds of standards with their
  required sections, and the rule for standards of managed folders. It cites
  only `STD` IDs, so `new-bundle` copies it unchanged.
- Procedure skill `s-standard-design`, generated from `## Authoring a standard`
  in five steps (brief or concept, outline or architecture, rules, integrate,
  verify). Step 1 starts at the idea: search the ideas folder, record an idea
  when none exists, and have it adopted into a roadmap item before the brief.
- Standard manifest `standards/bundle.toml` with its schema: bundle identity,
  limits, always-on briefings, skill groups, procedures, and on-demand files.
- Templates for the seven kinds of standards in `templates/standards/`
  (not vendored).
- `standards.py new-standard`: creates a standard from the template of its
  kind, adds its row to the prefix table and its entry to the manifest.
- `standards.py new-bundle`: creates a new standards bundle with skeleton
  standards, schemas, scripts, and the meta-standard.
- Placeholders `{{decide: <question>}}` for open decisions in a standard:
  `sync --check` lists each as an open item, and `sync --check --release`
  fails while one remains.
- New lints: `unlisted-standard`, `skill-ref`, `purpose-section`,
  `anchor-line`, `vanished-id` (with `--base <ref>`), `changelog` (with
  `--base <ref>`), and `retired-owner`.

Spec: standards-authoring@v1

- Diagram rules (`ARC-051` to `ARC-059`, architecture standard, new section
  *Diagrams*): diagrams are Mermaid source reviewed in the diff (Structurizr
  DSL for multi-view C4 models), one view per question, a title, scope and
  legend, labelled arrows, a cited source for every key element, a text
  alternative, no colour-only meaning, and updates in the same change as the
  structure. New procedure skill `s-architecture-diagram`. Roadmap item
  `RM-1`; lessons from studying archify (not adopted) are in the idea file.
- `roadmap.yaml` for this repository, with `RM-1`.

### Changed

- The always-on word cap rises from 900 to 950 to make room for the
  `s-standard-design` description; it is now a limit of `standards/bundle.toml`.
- `standards/README.md`: Conventions and Rule IDs keep only pointers to
  `standard-design.md` and the prefix table, now with the `STD` row.
- `host-gated-release-conformance.md`,
  `human-controlled-host-phase-execution.md`, and
  `software-verification-and-release-engineering.md`: the first heading is
  now `## Purpose and scope`; no rule changes.
- `compatibility-and-machine-interfaces.md`: adds the Semantic Anchors line;
  no rule changes.
- Skill descriptions of `s-architecture`, `s-host-gated-release`,
  `s-application-engineering`, `s-pause`, and `s-resume` are shorter, to keep
  the always-on budget under 950 words with room for new standards (now 934).
- `migrations.md` has one owner skill, `s-spec-driven-development`;
  `s-git-branching` reads it on demand and `s-roadmap` no longer includes it.
  A standard in two skill groups, or in two on-demand lists, now fails
  `lint.manifest` (`SAU-010`).

## [3.0.0] - 2026-12-06

Major release: standards gain rule IDs, repository settings, and new
standards for security, operations, language guides, and governance.
All new rules apply from adoption. Items marked **Breaking** need changes to
existing files or settings; see *Migration*.

### Added

- Rule IDs for every normative rule (`<PREFIX>-<NNN>`, `LNG-<LANG>-<NNN>`),
  with a prefix table, reference and retirement rules in `standards/README.md`;
  `standards.py` checks format, uniqueness, prefixes, and references.
  **Breaking**
- Repository settings file `standards.toml` (profiles, languages, reviewed
  rule exceptions with expiry, writing language, merge approval mode, ticket
  system, agent models and services, repository classification), schema
  `schemas/repository-settings-v1.schema.json`, validated by
  `standards.py check`. **Breaking**
- `working-agreement.md`: always-on working agreement with the
  non-negotiables, written into every `AGENTS.md`.
- `application-security.md`, `secrets-data-and-cryptography.md`,
  `software-supply-chain.md` (split from the former security standard, see
  *Removed*), adding: threat model per external surface, security headers,
  CORS, cookies, no authorization by client IP or forwarded headers,
  identity-and-tenant allowlists, neutral host names, gates that never install
  system packages or elevate; a step-by-step security review with severities
  and dispositions; secrets distinct per environment and instance,
  least-privilege expiring tokens, redaction in every profile; a class for
  every repository (`repository.classification`) and data store, retention and
  deletion per store; cryptography allow and forbidden tables, verified TLS
  1.2 or newer; a licence table, licence scan, SBOM for every published
  package, image, binary, and archive, dependency alerts, static security
  analysis on every pull request that changes code or dependencies, and
  vulnerability fix deadlines.
- `operations-and-deployment.md`: health endpoints, hardened containers,
  resource limits, default-deny ingress, HTTPS only, no debug endpoints or
  seeding in production, runbooks with required sections, synthetic-only test
  instances, and database migrations.
- `language-guides.md` and `languages/` guides for Python,
  TypeScript/JavaScript, Go, Rust, Zig, C, Shell, SQL, Dockerfile,
  Terraform/HCL, and Ansible: style sources, doc comments, toolchain,
  verification commands, library lists, and language rules.
  Library lists cover validation, HTTP, CLI, database, logging, and tests
  where the language has an established choice.
- `repository-documentation.md` (prefix `RDO`): documentation rules for
  every repository (documentation as code, `docs/` layout, writing language,
  documentation impact, changelog, writing quality), split from the
  open-source documentation strategy, which keeps public presentation
  (`DOC-002`, `DOC-009` to `DOC-015`, `DOC-056` to `DOC-059`, `DOC-068`,
  `DOC-073` to `DOC-075` become `RDO-001` to `RDO-016`; former IDs stay
  resolvable). `RDO-017` (new) carries "documentation follows
  implementation" from the retired `DOC-001`. The `s-public-docs` skill
  lists it.
- `migrations.md` (prefix `MIG`): the one-time migrations and the legacy
  states they leave, moved out of the Git, layout, and roadmap standards
  (`GIT-072`, `SPL-043` to `SPL-045`, `RMP-043` to `RMP-045` become
  `MIG-001` to `MIG-007`; former IDs stay resolvable). The skills
  `s-git-branching`, `s-spec-driven-development`, and `s-roadmap` list it.
- `iso-27001-control-mapping.md`: informative mapping of rules to ISO/IEC
  27001:2022 Annex A controls, with conformity evidence; no certification
  claim.
- `security-testing.md` (prefix `SCT`): defensive security testing of our own
  systems only: default-deny target scope, no active tests on production
  without an exception, a security test plan per vulnerability class and
  profile (`SCT-007`, `SCT-008`; every repository), fuzz tests for untrusted
  parsers, an authorization matrix across tenants or principals, advisory
  lookups that send only package coordinates, verification status `reproduced`, `static`, or `unconfirmed`,
  differential evidence, suppressions with approver and release review. The
  `s-security` skill lists it; the procedure skill `s-security-test` carries
  the test run. The ISO mapping covers 8.34 and a security-test-run check.
  **Breaking**: every repository needs a security test plan.
- Application security: SSRF allowlist after DNS and on redirects, output
  encoding per context, CSRF token or origin check, open-redirect allowlist,
  request size, rate, and concurrency limits, and token verification
  (`SEC-029` to `SEC-034`); review findings state their verification status
  (`SEC-035`); static sites whose host cannot set headers use the headers
  the platform allows and a `meta` Content-Security-Policy (`SEC-036`). The
  review steps form the procedure skill `s-security-review`. **Breaking**:
  `SEC-029` to `SEC-034` are new MUST rules.
- Agent-native product interfaces: adversarial tests run from a versioned
  corpus with deterministic oracles (`ANI-052`).
- Procedure skills rewrite relative Markdown links to bundle paths.
- Architecture: lint-enforced code quality and function length, Rule of
  Three, never swallow errors, never cross bounded contexts, code as agent
  input (no workarounds; nuance-heavy constructs lint-banned outside their
  layer), comments and doc comments, feature-flag registry and guarded debug
  code (release flags required in deployed services and user interfaces),
  ADRs at `docs/adrs/NNNN-<slug>.md`. **Breaking** for the ADR location.
- Session pause and resume (`AUS-021` to `AUS-027`) with the procedure
  skills `s-pause` and `s-resume`: a verified handover in
  `.agents/handover.md` on the work branch.
- The standards are self-sufficient: rules, skills, and scripts depend on no
  external process tool or agent framework.
- Execution budget: models and cost (`BUD-015` to `BUD-020`): cheapest
  model that does the task reliably, default reasoning effort, do small work
  yourself or continue the agent holding the context before starting a fresh
  one, narrow self-sufficient briefs, disjoint file ownership for parallel
  writers, and recorded usage per delegated batch. Replaces `SDD-025`.
- Agents: fix the code, not the prompt (repeated corrections become
  deterministic checks), `AGENTS.md` as canonical instructions, agent
  inventory entries.
- Specifications: kinds `concept`, `architecture`, and `feature` linked by a
  required `basis` in `SPEC.toml`; changes start at the highest affected
  kind; a required `## Security and data` section. **Breaking**
- Git: merge approval modes `owner` (default), `second-person`, and
  `pre-approved` for bounded change classes; risky changes and failing checks
  always need a person; feature, fix, and hotfix workflows; Boy Scout
  cleanups in their own commit; release candidates deploy only to integration
  or staging.
- History view `scripts/git-graph.py` (installed as `.standards/git-graph.py`):
  one self-contained HTML page with history graph, releases, and
  specifications.
- Verification: review the proof, not the diff; agents drive the running
  application for UI work; property-based tests (SHOULD) and formal methods
  (MAY); all gates are local. Parsers, decoders, and archive readers of
  untrusted input MUST have fuzz or property tests (`VER-044`). **Breaking**
- Documentation: configurable writing language (default English, code
  identifiers always English), managed `docs/specs/`, `docs/adrs/`,
  `docs/dev-notes/` kept out of user navigation, inverted pyramid, changelog
  entry for every user-visible change.
- User-interface design: a product design file `DESIGN.md` for the `ui`
  profile and for documentation sites that depart from the company theme
  (`UID-010` to `UID-014`: fixed sections, product decisions only, brand
  version recorded, brand wins), design tokens by role instead of literals
  (`UID-015`, `UID-016`), component states and empty, loading, error, and
  no-permission views (`UID-017`, `UID-018`), light and dark appearances
  (`UID-019`), layout and touch targets (`UID-020`, `UID-021`), tabular
  figures (`UID-022`), motion, icons, and synthetic screenshots (`UID-023` to
  `UID-025`), charts (`UID-026`, `UID-027`), usability reviews with
  *Nielsen's 10 Usability Heuristics* (`UID-028`), UI evidence per
  appearance (`UID-029`), prohibited patterns (`UID-030` to `UID-035`), and
  ANSI terminal colors (`UID-036`). New procedure skill `s-design-system`.
  **Breaking** for repositories with the `ui` profile.
- Optional `[design]` table in `standards.toml` (`file`, `brand`); existing
  settings files stay valid. `standards.py check` checks the design file
  (exists, sections in order, brand version) for the `ui` profile or a
  `[design]` table, and warns on hex and `rgb()` color literals in it.
- Agent-native product interfaces: new section *Building an MCP server*
  (`ANI-053` to `ANI-071`) for every MCP server the company builds,
  read-only resource servers included: task-shaped, prefixed tools;
  descriptions written for the model; error-preventing parameter types;
  result size caps, cursors, `outputSchema` with a text copy, `isError`
  results; progress and cancellation; annotations mapped to side-effect
  classes, hints only; resources, tools, prompts, and elicitation; no startup
  scan, stdio hygiene, startup and exit times; the official SDK pinned, new
  majors within 6 months, the previous protocol revision kept for 6 months;
  conformance tests with the MCP Inspector or an SDK client, core unit
  tests, list golden fixtures, agent evaluations; lockfile-pinned releases,
  a registration snippet without secret values, generated tool reference.
  Targets MCP specification `2026-07-28` (checked 2026-12-06; sources in
  the standard's *References*). New procedure skill `s-mcp-server`;
  `PRF-012` and `AIA` point to it, and the official MCP SDKs join
  `LNG-PY-010`, `LNG-TS-010`, `LNG-GO-009`, and `LNG-RS-009`. **Breaking**
  for repositories with the `mcp-server` profile.

### Changed

- Specifications move from `spec/<slug>/vN/` to `docs/specs/<slug>/vN/`;
  branch names, tags, and `<slug>@vN` references are unchanged. **Breaking**
- Development notes move to `docs/dev-notes/` with dated entries; the roadmap
  standard alone owns them. **Breaking**
- Rules stated in two standards now have one owner; the other side points to
  it and its ID is listed under `## Retired rules`.
- Host-gated release rules have one owner each: retries (`VER-025`) and
  missing prerequisites (`SEC-028`). The general rules on separate evidence
  and journals (`LOG-013`), portable locators (`CMP-012`), and
  operator-interface rendering tests (`VER-037`) stay in their standards;
  `HCP-014`, `HCP-010`, and `HCP-027` apply them to host-gated releases.
- Specification lifecycle rules live in the layout standard and the cycle:
  concept first (`SPL-006`), `Spec:` lines (`SPL-039`), phase merge
  (`SDD-039`), roadmap status after merge (`RMP-029`); the Git standard points
  to them.
- Force-pushes to `release/*` are prohibited (`GIT-068`). **Breaking**
- Pushing is deliberately relaxed (`GIT-073`, new): agents push their own
  `feat/`, `fix/`, `chore/`, and `spec/` branches and push a `release/*`
  branch to open its pull request without asking. The old rule "an agent
  pushes only when the owner asked" (`AUS-024`) no longer applies. Merging,
  and pushing to `main`, `lts/*`, or a tag, still need approval under
  `approval.mode`.
- Contradictions resolved: `agents.models`
  role names are `default`, `review`, or repository-defined, and `[agents]`
  is required only where the repository uses AI agents (`ABL-015`); the
  `AGENTS.md` entry-point rule moves to `ABL-043` (was `DOC-079`); outcome
  words follow `CMP-005`; "profile" now means only an application profile.
- `PRF-036` (new) owns "not applicable" (reason stated where the artifact
  lives, no approval) versus "exception" (`repository.exceptions` with a
  person's approval and expiry; `accepted` findings and quarantined tests are
  time-boxed exceptions); the verification, cycle, security, and data
  standards cite it.
- Always-on briefings are shorter: the communication briefing drops from
  131 to about 110 words with the same meaning; `COM-024` and `COM-025` own
  sub-agent briefs and reports (was also `BUD-018`); `BUD-007` merges into
  `BUD-017`; `COM-016` repeated `COM-001` and is retired.
- "Records and where they live" (`RMP-046`, new): one table of where the
  cycle record, usage, Mikado graph, verification checks, threat model, flag
  registry (`flags.toml`), agent inventory (`.agents/inventory.toml`), and
  handover are kept. "Non-trivial" roadmap items are defined (`RMP-036`).
- Principles that only repeated later rules are un-numbered prose citing
  those rules (`BUD-001`, `BUD-004`, `SDD-006` to `SDD-009`, `ARC-001`
  retired); the uncheckable `AUS-012`, `AUS-019`, `AUS-020` become
  informative.
- Smaller duplicates have one owner: test isolation (`VER-011`), release
  record (`VER-038` to `VER-040`), accessibility (`UID-008`), "planned is
  not released" (`RMP-006`), MCP tool contracts (`ANI-020`), roadmap and
  development-note rules (`RMP`), Ubiquitous Language (`ARC-011`), tool
  configuration and suppressions (`LNG-008`, `LNG-012`), secrets in
  configuration (`SDC-001`), *Definition of Done* (`RMP-025`, extended by
  `SDD-048`), machine-output streams (`LOG-008`), and `--dry-run` (`CLI-031`,
  new). Retired: `GIT-024`, `GIT-040`, `VER-033`, `AIA-026`, `AIA-028`,
  `AIA-036`, `DOC-001`, `DOC-005`, `DOC-006`, `DOC-053`, `DOC-055`,
  `CFG-013`, `ISO-003`, `LNG-006`. `SDC-001` now covers every configuration
  file and layer.
- Shorter text: the ISO mapping lists ISMS-only controls in one paragraph;
  approval channels (`GIT-061` to `GIT-066`), the verification standard's
  release-identity prose, and the relationship sections of the AI-agent
  accessibility and agent-native standards are condensed; section
  references (§) become rule IDs. The shared MCP server rules that no
  repository could meet (`AIA-019`, `AIA-032` to `AIA-034`) are retired;
  `AIA-018` keeps the SHOULD and MAY; version reporting and startup time
  move to `ANI-063` and `ANI-064`.
- `VER-002` alone states the no-CI rule, now including "no
  `.github/workflows/`"; repository-host settings are not CI.
- Architecture documentation is the content of a frozen `architecture`
  specification instead of free documentation. **Breaking**
- Language idioms move from the architecture standard to the language guides.
- The application profiles' applicability record becomes `standards.toml`.
- Agent-native interface rules `PW-AGENT-*` are renumbered `ANI-*`; the old
  IDs stay resolvable through a former-ID table.
- Generated skills are renamed from `standard-<group>` to `s-<group>`
  (`ABL-042` reserves the `s-` prefix); `sync` and `install` remove the old
  `standard-*` skills and links. New skills `s-operations` and
  `s-language-guides`; skill descriptions updated. **Breaking**
- Skills: each description has at most about 35 words, precise triggers, and
  a "Not for ... (s-x)" clause. New `s-repository-settings` (application
  profiles, from `s-application-engineering`) and `s-host-gated-release`
  (host phases and their conformance cases, from `s-release-engineering`).
  `s-security` lists the ISO mapping to read on demand instead of inlining
  its briefing. Skills no longer list boilerplate sections such as
  *Purpose and scope* or *Retired rules*.
- The bundle lint also checks the always-on size: a skill description has at
  most 40 words and a "Not for" clause, a briefing at most 80 words (140 for
  the communication briefing), and the always-on briefings plus all skill
  descriptions at most 900 words.
- Deterministic checks in `standards.py`, each citing its rule ID.
  `check` and `sync --check` fail on `.github/workflows/` (`VER-002`,
  `DOC-070`), on a `roadmap.yaml` that breaks the new
  `schemas/roadmap-v1.schema.json` or its references (duplicate IDs, unknown
  dependencies, absent development notes, unresolved or unfrozen specs;
  `RMP-041`), and on a harness pointer file that does not link `AGENTS.md`
  (`ABL-029`). They warn on a missing `[agents]` table (`ABL-015`) and on a
  TODO or FIXME without a ticket (`ARC-034`). `check-specs` fails on ADR file
  names or reused numbers (`ARC-048`), unresolved `decisions` in `SPEC.toml`
  (`SPL-027`), development-note names and undated or out-of-order entries
  (`RMP-037`, `RMP-038`), and `.agents/handover.md` on or at `main`
  (`AUS-021`). The bundle lint warns on retired IDs in the ISO mapping
  (`ISO-002`); `sync --check` warns on near-duplicate rules. **Breaking**
  for repositories with such files.
- The checks also report files that are not UTF-8 or that resolve outside
  the repository, duplicate keys in `roadmap.yaml`, and a cancelled item with
  an empty `decisions` and no `rationale` (`RMP-020`). The roadmap schema
  accepts GitHub issue numbers in `issues` (`RMP-015`); an unquoted version
  or date in `target` gets a "quote it" fix (`RMP-013`). Without PyYAML, the
  YAML subset reader rejects input it would read differently from PyYAML. A
  ticket for `ARC-034` is `#123`, a key such as `PROJ-123`, or a URL;
  `UTF-8` and similar names do not count. A handover file on an unknown
  branch (detached HEAD) warns instead of failing.

- AI-agent accessibility: the read-only MCP resource server becomes SHOULD
  (MAY until the shared server exists); the Markdown product guide and
  generative-discovery files stay required.
- Agent building: skills state only the skill fields; a missing persona means
  the company default; skills need evaluation cases only when they run on
  their own; a model or technique comparison becomes an ADR only when the
  choice changes.
- Accessibility: *WCAG 2.2 AA* is the binding level, plus reduced motion
  (`UID-008`); the documentation and AI-agent accessibility standards cite
  `UID-008` instead of restating it. `UID-006` no longer repeats the
  color rule of `UID-008`. **Breaking**
- Follow-ups in the brand repository, not part of this release: a chart
  palette for `UID-027`, and tokens in the *Design Tokens (W3C DTCG)*
  format.
- Semantic Anchors catalog pin moved to `b297e1b` (2026-11-29). Risky
  changes (`GIT-058`), destructive CLI confirmation (`CLI-011`), and agent
  capability classes (`ANI-019`) use *One-Way Door / Two-Way Door Decisions*
  and *Blast Radius*; user documentation pages follow *Every Page is Page
  One* (`DOC-082`, new).
- Semantic Anchors conventions: every standard that uses italic anchors
  links the catalog; the *GitHub Flow* deviations name the missing CI
  (`VER-002`); `ABL-020` states its three *Progressive Disclosure* levels as
  a deviation from the canonical two.
- Rules that restated a Semantic Anchor now name it and keep only the
  company deviations: `ARC-010`, `ARC-017`, `ARC-048`, `VER-010`,
  `ABL-021`, `ABL-037` (*FMEA*), `ABL-039` (*Nelson Rules*), `AUS-013`
  (*P.A.R.A. Method*), `AUS-016`, `DOC-036`, `DOC-038` (*Inverted Pyramid
  Style*), `RDO-015`, `GIT-017`, `GIT-022`, `REF-001`, `REF-004`,
  `REF-007`, `REF-011`, `LOG-002`, `CLI-003`, and the EARS step of the
  spec-driven cycle.
- Rules that use a catalog concept now name its Semantic Anchor: *Semantic
  Versioning (SemVer)* (`GIT-041`, `CMP-001`), *Property-Based Testing*
  (`VER-012`), *TDD, Chicago School* (`SDD-036`), *Testing Pyramid*
  (`SDD-020`), *Principle of Least Privilege* (`ABL-006`, `SSC-015`,
  `ANI-018`, `OPS-003` to `OPS-009`), *Poka-Yoke* (`ABL-025`), *Hemingway
  Bridge* (`AUS-023`), *50/72 Rule* (`COM-022`), *SSOT* (`DOC-080`),
  *Meaningful Human Control* (`GIT-058`, `ABL-007`), *Defense in Depth*
  (`SEC-022`, `SEC-031`), and *Blast Radius* (`SCT-004`).

### Removed

- `security-and-software-supply-chain.md`, split into the three security
  files above; no rule was dropped. **Breaking**
- The rule that vision and architecture are documentation, not contracts.
- `ARC-018` (Rule of Three), now part of *DRY (Don't Repeat Yourself)* in
  `ARC-017`.

### Migration

1. Install v3.0.0 (the scripts need Python 3.11 or newer), then create
   `standards.toml` in the repository root, including `[agents]` when the
   repository uses AI agents (`ABL-015`).
2. On one `chore/` branch: commit `mkdir -p docs && git mv spec docs/specs`
   alone, then commit `git mv dev-notes docs/dev-notes` with updated `devNote`
   paths, documentation links, and agent-instruction paths, and squash-merge
   per `MIG-002` and `MIG-007`. Frozen hash manifests and tags stay valid.
3. Move existing ADRs to `docs/adrs/NNNN-<slug>.md`; move architecture
   documentation into an `architecture` specification at its next change.
4. Before the next specification version freezes, draft and freeze a
   `concept` or `architecture` specification (`SPL-005`; a small product MAY
   use one `architecture` specification with a `## Concept` section).
5. New specification versions carry `kind` and `basis` and a
   `## Security and data` section in `requirements.md`; frozen legacy
   versions stay valid as `feature`.
6. Update links to `security-and-software-supply-chain.md`.
7. Repositories with the `ui` profile: create `DESIGN.md` with the
   sections of `UID-012` and record the brand version (`UID-011`); use the
   `s-design-system` skill.
8. Create the security test plan of `SCT-007` with the verification checks,
   one row per applicable class of the `SCT` checklist and a reason for each
   class that does not apply.
9. Review the code against the new MUST rules `SEC-029` to `SEC-034` and
   `VER-044`, and fix gaps or record exceptions (`PRF-036`).
10. Repositories with the `mcp-server` profile: check each server against
   `ANI-053` to `ANI-070`; add the list fixtures, the conformance test, and
   the agent evaluation, and fix gaps or record exceptions
   (`PRF-036`). Use the `s-mcp-server` skill.
11. Run `python3 .standards/standards.py check` and
   `python3 .standards/standards.py check-specs --base main`.

## [2.3.0] - 2026-11-08

### Added

- Agent building: definitions add context, authority, and output examples;
  named agents keep their role visible and disclose AI in external messages;
  instructions carry no emotional appeals, rewards, or invented urgency;
  skill authoring rules (frontmatter with when and when not, declared inputs
  and outputs, `references/` loaded on need, function-named chaining);
  review cadence (at least quarterly) with sessions that end in an approved
  definition diff.
- Agent use: agents draft outward-facing text for a person to send, unless
  their authority grants a bounded message class; batch-run rules (plan
  questions first, resumable progress, category with action per item,
  escalations as one batch); simulated personas are labelled and never count
  as evidence.

### Changed

- User-interface design: the brand repository's released brand contract is
  authoritative; standards and skills never restate brand values.

## [2.2.0] - 2026-11-08

### Added

- `standards/agent-building.md`: agent definitions state job, persona as Big
  Five (OCEAN) levels with a company default profile, instructions, tools,
  model, and evaluation; design with DMADV, SOTA check, control-chart evals.
- `standards/agent-use.md`: what to delegate (Value Stream Mapping), open
  work (GTD), knowledge and memory (BASB), improvement (PDCA), adoption (Team
  Topologies, Kotter).
- `standards/user-interface-design.md`: Dieter Rams, Progressive Disclosure,
  Apple HIG, Adobe Spectrum as behavior reference, Bringhurst typography,
  accessibility for all interfaces.
- `standards/command-line-interface-design.md`: a shared CLI baseline and
  three command-grammar styles to choose from per CLI (Unix utility,
  verb–resource as in kubectl, object–action as in OpenStackClient), recorded
  in an ADR; part of the `standard-application-engineering` skill.
- Skills `standard-agent-building`, `standard-agent-use`, `standard-ui-design`;
  application profile "AI agent".
- Semantic Anchors applied across the standards: KISS, YAGNI, Deep Modules,
  Conway's Law, DRY, CUPID, GoF, Design by Contract, Defensive Programming,
  ISO/IEC 25010, SOTA (architecture); Chesterton's Fence (refactoring);
  50/72 Rule (commits, titles up to 72 characters); OWASP Top 10 (security);
  Plain Language, ASD-STE100, Progressive Disclosure, MECE (documentation);
  Pyramid Principle, MECE, Plain Language (communication); Unix
  Philosophy (CLI design); Laddering, MECE tasks, ISO/IEC 25010, PDCA
  (spec-driven cycle).

### Changed

- Squash-merge titles may not exceed 72 characters (*50/72 Rule*); before,
  there was no limit.
- Refactoring procedure gains a *Chesterton's Fence* step (steps renumbered
  2–7). Untrusted input is validated where it enters and again before
  filesystem or process use. Security, refactoring, and documentation
  briefings name their new rules.
- Semantic Anchors catalog pin moved to `6554641a` (2026-11-06); anchor names
  aligned with catalog titles (SOLID Principles, Test Double (Meszaros),
  Domain-Driven Design according to Evans).

## [2.1.0] - 2026-11-07

### Changed

- Resolved contradictions across the standards: release tags bind the approved
  tree (artifacts precede the squash commit); roadmap `done` and `released`
  are set by follow-up `chore/` pull requests; product releases always use
  SemVer; no secret in any configuration layer; side-effect-free MCP tools are
  outside the agent-native standard; stdio MCP servers log to stderr; the
  execution budget no longer assumes CI.
- A final release may differ from its last accepted release candidate only in
  version metadata and changelog (previously: not silently).
- Added the MCP server application profile and a conventions section
  (Semantic Anchors pin, RFC 2119 keywords, briefings) in `standards/README.md`;
  every standard using anchors points to it.
- Condensed duplicated rules into references (Git spec and release record,
  host-phase coverage, documentation roadmap section, test-ready definition)
  and shortened several agent briefings without changing rules.
- Shortened the release-note template to one paragraph, removed the aibox
  example paragraphs and non-normative reference links, merged two
  AI-accessibility principles into the MCP tools section, moved TUI layout
  tests into the host-phase operator contract, and reduced the communication
  pre-send check to a reference to its rules.

## [2.0.0] - 2026-11-06

### Added

- `standards/specification-layout-and-lifecycle.md`: every feature has a
  specification in self-sufficient `spec/<slug>/vN/` directories (`SPEC.toml`,
  EARS requirements, interface catalog, journeys); freezing by owner
  approval, `FREEZE.sha256`, squash merge, and tag `spec/<slug>/vN`; frozen
  versions are never edited or deleted.
- `standards.py check-specs [--base <ref>]` validates layout, freeze hashes,
  tags, `CHANGES.md`, and immutability.
- Roadmap field `specs` (`<slug>@vN`).

### Changed

- **Breaking:** the spec-driven cycle freezes specification versions per
  feature instead of a phase contract; a phase references its features'
  specifications.
- **Breaking:** spec branches are always versioned: `spec/[<issue>-]<slug>-vN`.
- The small-change path freezes the next specification version first.

## [1.0.0] - 2026-11-06

### Added

- First public release of the projectious.work standards: 18 standards,
  agent skills, and `scripts/standards.py` to install, regenerate, and check
  them in a repository.
