# standards: requirements (concept, v15)

Normative, *EARS* style. IDs `STS-NNN` are unique in this slug, never reused.

## Problem

- **STS-001** The product SHALL give projectious.work repositories one self-sufficient set of
  engineering and agent-operation rules, so that people and AI agents in different repositories
  apply the same rule from the same text.

## Users

- **STS-002** The product SHALL serve four user groups: the standards owner and maintainers; product
  repositories and their people; AI agents working in those repositories; organisations that
  bootstrap their own bundle.

## Scope

- **STS-003** The product SHALL consist of the standards text (one Markdown file per standard, each
  ending with an agent briefing), the generated agent views, the project templates of `STS-054`, and two
  Python scripts that need only the
  standard library and git, each shipped as one file: the tool `standards.py`, and `git-graph.py`, which
  shows the history of a repository as a page.
- **STS-004** The product SHALL be released as versions; a consumer SHALL vendor one released
  version into its repository.
- **STS-005** The product SHALL depend on no external process tool, agent framework, or CI system to
  produce, install, or check the bundle.
- **STS-006** The product SHALL follow the specification chain concept, architecture, feature for
  its own changes; this specification is the first.

## Non-goals

- **STS-007** The product SHALL NOT be a policy engine or a hosted service.
- **STS-008** The standards SHALL NOT contain MCP servers, tool catalogs, or marketplaces; these
  live in their own repositories.
- **STS-009** The standards SHALL NOT contain third-party text copied without attribution; ideas are
  restated, and adapted text names its source (`standards/sources/`).
- **STS-010** The product SHALL NOT provide a CI workflow; its gates run locally (`VER-002`).

- **STS-011** The product SHALL NOT support layering several bundles in one repository; a
  repository uses exactly one bundle, and bundles share no namespaces.

## Product capabilities: the bundle and its rules

- **STS-012** Every normative rule SHALL carry a stable rule ID, defined exactly once; every
  reference SHALL resolve to a defined or retired ID, and `check` SHALL fail otherwise.
- **STS-013** Each topic SHALL have one owning standard; other standards refer to it.
- **STS-014** The bundle's standards SHALL follow the meta-standard `standard-design.md`, and `check`
  SHALL enforce its machine-checkable parts.
- **STS-015** The always-on content delivered to an agent (briefings plus all skill descriptions)
  SHALL NOT exceed 1,100 words.

## Product capabilities: installing and delivering

- **STS-016** When a user installs a released version into a repository, the repository SHALL contain
  the vendored bundle with its exact version recorded, the generated agent skills, and the always-on
  block in its `AGENTS.md`.
- **STS-017** If the source is not a released version, then install SHALL refuse unless the user
  explicitly allows it.
- **STS-018** When a user installs a newer release over an installed one, the repository SHALL end in
  the new release's state with no stale generated views.
- **STS-019** When a user regenerates the agent views, they SHALL match the vendored bundle; in check
  mode nothing SHALL be written and a stale view SHALL fail.
- **STS-020** Regeneration SHALL leave all `AGENTS.md` content outside the generated block unchanged.

## Product capabilities: checking

- **STS-021** When a user checks a repository, the tool SHALL fail on local edits to the vendored
  bundle, drift between bundle and generated views, rule-integrity violations, and an invalid
  `standards.toml`.
- **STS-022** When a user checks specifications, optionally against a base ref, the tool SHALL fail
  on violations of the specification layout standard.
- **STS-023** Each failure SHALL name the file and cause, and the tool SHALL distinguish a failed
  check from a usage error by its exit status.
- **STS-024** The tool SHALL need only Python 3.11 or later and git.

## Product capabilities: agents working under the standards

- **STS-025** While an agent works in a consumer repository, the always-on block SHALL be present in
  its `AGENTS.md`, and the agent SHALL find each full standard at the path its skill names.

## Product capabilities: modularization levels

- **STS-039** A repository SHALL choose one modularization level in `standards.toml`: `none` (no
  modularization rules), `minimal` (*Hexagonal Architecture* and *Domain-Driven Design*), or
  `advanced` (`minimal` plus a module tree). Without a choice the level SHALL be `minimal`, so that
  an existing repository keeps its rules.
- **STS-040** When a repository chooses `advanced`, the check SHALL fail if its declared module tree
  is absent or breaks the tree rules. The tool SHALL check the declaration only; the repository's own
  language tool checks the code, and the tool never runs it (`STS-007`, `STS-036`).

## Product capabilities: feature flags

- **STS-041** Where a repository keeps a flag registry (`flags.toml`), the check SHALL fail if an entry
  is incomplete or a flag is listed twice, and SHALL warn about each flag whose removal date has
  passed. A passed date alone SHALL NOT make any check fail, the release check included. A repository
  without a registry SHALL get no finding about flags.
- **STS-042** The standards SHALL define the safe state of a flag: release and experiment flags are off
  unless switched on deliberately, and an operational flag states its own default. The tool SHALL
  check the registry only, never the code (`STS-007`).

## Product capabilities: choice of models

- **STS-043** The product SHALL include a skill that researches current AI models and proposes, per
  project, which model does which type of task. Its candidates are the providers of a base list in the
  bundle and the project's own models, without those the project excludes. It SHALL recommend only
  models the project can use, and a person SHALL approve every change.
- **STS-044** Prices, scores, and recommendations SHALL live in a file of the project (`models.toml`),
  each value with its source and date, never in the bundle. Where the file exists, the check SHALL fail
  on contradictions in it and SHALL warn when it was not refreshed in time. A passed date alone SHALL
  NOT make any check fail. A repository without the file SHALL get no finding about models.
- **STS-045** The tool SHALL draw from this file, offline, a chart of quality against cost and a matrix
  of task types and models, which show the models the project uses. The research is the agent's work;
  the tool SHALL NOT fetch data (`STS-036`).

## Product capabilities: layered settings

- **STS-046** Selected values of the rules SHALL be settings: the bundle holds the default and the owning
  rule of each, a profile MAY have its own default, and a repository MAY set its own value in
  `standards.toml`. The most specific value SHALL apply. Where the bundle allows only stricter values, a
  weaker one SHALL need an approved exception; without one it SHALL NOT apply and the check SHALL fail. A
  repository that sets nothing SHALL keep the defaults.
- **STS-047** People and agents SHALL be able to ask the tool, offline, for the value in force of each
  setting and where it comes from. The generated agent views SHALL name each number that differs from
  the default.

## Product capabilities: contracts that people can approve

- **STS-049** Each new specification version SHALL start with a summary in plain words (what it is about, what
  changes, what is to be approved, what it promises, and the contract in prose) and SHALL show the diagrams
  and screen designs that fit its kind, or give the reason why one does not apply. It SHALL state its goal,
  limits, success criteria, assumptions, decisions, risks, open points, quality, and way back, and for each
  requirement how it is verified. The check of specifications SHALL fail when one is missing. Versions frozen
  before SHALL stay valid.
- **STS-050** People and agents SHALL be able to have the tool make, offline, one readable HTML page of the
  specification versions a person is asked to approve. It SHALL start with the summaries, show what
  changed, and identify the exact content that the approval covers. An agent that asks a person to review
  or approve specification versions SHALL hand over this page with the request.

## Product capabilities: authoring standards

- **STS-026** The product SHALL include a meta-standard `standard-design.md` (prefix `STD`) that owns
  how a standard is written; the bundle README SHALL keep only pointers to it.
- **STS-027** The product SHALL include a skill `s-standard-design` that guides creating a standard
  through brief or concept, outline or architecture, rules, integrate, and verify.
- **STS-048** People and agents SHALL be able to ask the tool, offline, what depends on a rule before
  they change it: the skills that carry its standard and every place that cites its ID in the
  standards, the specifications, and the files of the repository.
- **STS-028** When an owner runs `new-standard` with the file name, prefix, kind, and title of the standard, the tool
  SHALL create a standard file with the required anatomy, register its prefix, and fail if the name or prefix exists.

## Product capabilities: releasing

- **STS-029** The product SHALL list every release in `CHANGELOG.md` (*Keep a Changelog*) and tag it
  `vX.Y.Z`.
- **STS-030** The product SHALL merge only with the owner's approval, after the local gates pass.
- **STS-051** People and agents SHALL be able to have the tool check a merged release or release candidate,
  offline, and set its tag in their clone. The tool SHALL set a tag only when every check passes and the
  caller names the approved commit, who approved it, and where. It SHALL never move, delete, or publish a tag.
- **STS-052** People and agents who review a change SHALL be able to have the tool list the changed files, offline,
  and check afterwards that the record of the review accounts for each of them. The tool SHALL also name each place
  where the change removes, skips, or changes an existing test, changes the settings of a check, or silences a
  finding, in every language that the standards have a guide for, and the record SHALL answer each. The tool SHALL
  state which files were left out and why. It SHALL NOT judge the change, and SHALL NOT claim that a file was read.
- **STS-053** The standards SHALL say in one table which checks a push, a merge, and a release need, on the main line
  and on an older supported line. A repository MAY change the table, except for a small core, whose change SHALL need
  an approved exception. People and agents SHALL be able to have the tool print the checks that are due, offline, and
  compare a proof with them. They SHALL be able to name the branch that a change goes to; then a check that this
  branch asks for SHALL stay due in the change that switches it off. Where a repository uses the table, the tool SHALL
  set a release tag only with a complete proof. The tool SHALL NOT run the checks (`STS-007`) and SHALL NOT claim that
  they ran. A repository that does not use the table SHALL keep its rules.
- **STS-054** People and agents SHALL be able to start a project with one command, offline: from the template of a
  language they SHALL get a small working example with tests, the checks that the guide of the language names, and the
  installed standards. There SHALL be a template for Python, TypeScript, Go, Rust, Zig, C, C++, and HTML with CSS.
  Templates SHALL stay in the standards repository; a project SHALL get only the files of its own. Before each
  release, every template SHALL be tried: a new project passes its checks, and they find a planted mistake. The
  command SHALL need neither a network nor the programs of the language; the installation of packages, the checks, and
  the trial do.
- **STS-055** The guides of languages with many libraries SHALL name at most one default library for each topic. A
  project SHALL be able to choose another one in its settings, without a reason and without an approval. The choice
  SHALL NOT lift the rules on security, licences, and new versions, nor the list of libraries to avoid.
- **STS-056** People and agents SHALL be able to have the tool count, offline and over many changes, which skills were
  used or missed, which rules were found broken and by whom, which checks were skipped, and which exceptions a
  repository has. The counts of skills and rules come from lines in the messages of merges, which agents write only
  where the repository has switched it on. These lines SHALL name no person, task, or conversation. The tool SHALL say
  how many changes have no such lines, SHALL give no verdict, and no count SHALL be a target or a gate. A repository
  that does not switch it on SHALL keep its files and rules.
- **STS-031** The standards text and the templates SHALL be public-safe: no internal strategy, customers, private
  repository names, or internal decision IDs.

## Product capabilities: bootstrapping another bundle

- **STS-032** When an owner runs `new-bundle` with a directory, a name, and an owner, the tool SHALL create
  a standalone bundle for another domain or organisation: conventions, ID scheme, generator, checker, and the
  meta-standard `STD` copied as-is.
- **STS-033** The new bundle SHALL contain skeleton standards for specification chain, Git, and
  verification: structure kept, key decisions as marked placeholders, no company rule text; the new
  owner fills them using `s-standard-design`.
- **STS-034** A new bundle SHALL pass its own checks without edits, reporting each unfilled
  placeholder as an open item, not an error, and SHALL contain no projectious.work branding other
  than attribution and licences.
- **STS-035** When a skeleton standard is removed, the check SHALL fail while another standard
  references its IDs.

## Quality

- Performance efficiency: at most 1,100 words are always loaded (`STS-015`).
- Portability: Python 3.11 or later and git are enough (`STS-024`).
- Reliability: a second `sync` changes nothing (`STS-019`). The scenarios with their measures are in the
  architecture specification.

## Security and data

- **Surfaces and trust boundaries:** the tool reads local files and git metadata and writes only inside the target
  repository; it opens no network connection or listener. Trusted: the release checkout. Untrusted: repository content
  (`standards.toml`, `SPEC.toml`, Markdown), parsed and never executed. *STRIDE* threat model, with the state and the
  proof of each protection: architecture specification.
- **STS-036** The tool SHALL NOT evaluate repository content, build subprocesses from it, or write
  outside the target repository root, including through symlinks; `--base` values SHALL NOT be read
  as options.
- **Data:** standards text, project templates with invented data, the `.standards/` copy, `lock.json` (version,
  commit, SHA-256 hashes), generated skills, the `AGENTS.md` block. Class: public. A consumer's `standards.toml` and
  `docs/` keep that repository's class (`repository.classification`).
- **STS-037** The tool SHALL NOT transmit, log, or store file content outside the target repository.
- **Retention and deletion:** no store beyond repository files; git history and release tags are the
  retention, deletion is a repository operation.
- **Accepted risk:** `install` trusts the release checkout it is given. The owner can
  sign a release tag, but `install` does not verify signatures or tags: the owner controls the single
  source, and a consumer reviews the install diff in its own pull request.
- **Secrets:** none needed to install, sync, or check; releases use the owner's git credentials,
  never stored by the tool.
- **STS-038** The standards text, the templates, and the tool SHALL contain no secret, credential, token, or private
  host name.
- **Authentication and authorization:** none in the product; git-host write access and the owner's
  merge approval (`GIT-050`, `GIT-074`) are the only control. No tenants.
- **Cryptography:** SHA-256 only, for `lock.json` and `FREEZE.sha256` (`SDC-018`, hashing row); no
  encryption. Only git signs a release tag, with the owner's key (`release-tag --sign`); the tool handles no key.
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no network); `SDC-020`, `SDC-021` (no
  confidential data or keys at rest); `SEC-` rules on sessions, CORS, headers (no served surface);
  `OPS-` rules (no deployed instance).
