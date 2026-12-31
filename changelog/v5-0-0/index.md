# v5.0.0

> Major release: agents repair failing checks instead of asking for approval, and only deletions and releases always need a person.


Major release: agents repair failing checks instead of asking for approval, and
only deletions and releases always need a person. New specifications start with a
summary, and each approval comes with one page. Security rules cover products
with an AI model and a penetration test before each release. Four recommendations
become mandatory, and the migrations to v3.0.0 are removed. Follow the steps
under Migration.

## Added

- [Evidence-led work](https://github.com/projectious-work/standards/blob/v5.0.0/standards/evidence-led-work.md) (`EVD-001` to `EVD-017`)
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
- [EU obligations checklist](https://github.com/projectious-work/standards/blob/v5.0.0/standards/eu-obligations.md) (`EUO-001` to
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

## Changed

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

## Removed

- **Breaking:** `migrations.md` with `MIG-001` to `MIG-007`, the one-time
  migrations to v3.0.0. `GIT-069` and `SPL-038` lose their exceptions for them:
  squash merge is the only merge method, and frozen versions are never moved.
  `check-specs` still accepts frozen versions without `kind` and still reports a
  `spec/` directory. Roadmap: RM-22.

## Fixed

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

## Security

- The fixes above for symlinks and control characters matter where you run the tool
  in a repository that you do not trust.

## Migration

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


[GitHub release v5.0.0](https://github.com/projectious-work/standards/releases/tag/v5.0.0)


---
Source: https://projectious-work.github.io/standards/changelog/v5-0-0/index.md
