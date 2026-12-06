# standards: requirements (concept, v1)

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
  ending with an agent briefing), the generated agent views, and one stdlib-only Python tool,
  `standards.py`.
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

## Product capabilities: the bundle and its rules

- **STS-011** Every normative rule SHALL carry a rule ID of the form `<PREFIX>-<NNN>` (language
  guides `LNG-<LANG>-<NNN>`), defined exactly once in the file that owns its prefix; every reference
  SHALL resolve to a defined or retired ID, and `check` SHALL fail otherwise.
- **STS-012** Each topic SHALL have one owning standard; other standards refer to it.
- **STS-013** Each standard SHALL end with an `## Agent briefing` of at most six lines, except the
  always-on communication briefing.
- **STS-014** Where a standard uses an italic term, the term SHALL be a Semantic Anchor of catalog
  commit `b297e1b`; adopting a later catalog revision is a standards change.
- **STS-015** The always-on content written into `AGENTS.md` (briefings plus all skill descriptions)
  SHALL NOT exceed 950 words.

## Product capabilities: installing and delivering

- **STS-016** When a user runs `install` from a release tag against a repository, the tool SHALL
  vendor the bundle into `.standards/`, write `lock.json` (version, commit, file hashes), generate
  one `s-*` skill per standard group under `.agents/skills/` with `.claude/skills/` symlinks, and
  write the always-on block into `AGENTS.md` between the `COMPANY_STANDARDS` markers.
- **STS-017** If `install` runs from an unreleased state, then the tool SHALL refuse unless
  `--allow-unreleased` is given.
- **STS-018** When `install` runs again from a newer tag, the tool SHALL replace the vendored bundle
  and regenerate the views, and skills of older naming (`standard-*`) SHALL be removed.
- **STS-019** When a user runs `sync`, the tool SHALL regenerate the skills and the `AGENTS.md`
  block from the bundle; with `--check` it SHALL write nothing and exit 1 when a view is stale.
- **STS-020** The tool SHALL leave all content of `AGENTS.md` outside the markers unchanged.

## Product capabilities: checking

- **STS-021** When a user runs `check` in a consumer repository, the tool SHALL exit 1 on local
  edits to `.standards/`, drift between bundle and views, bundle lint failures (rule IDs, briefings,
  skill descriptions, always-on size, relative links), and an invalid `standards.toml`.
- **STS-022** The tool SHALL validate `standards.toml` against
  `schemas/repository-settings-v1.schema.json`.
- **STS-023** When a user runs `check-specs [--base <ref>]`, the tool SHALL validate `docs/specs/`
  as the specification layout standard defines.
- **STS-024** The tool SHALL use exit code 0 for success, 1 for check failures and operational
  errors, and 2 for usage errors, and SHALL print an actionable message with file and cause for each
  failure.
- **STS-025** The tool SHALL require only Python 3.11 or later and git.

## Product capabilities: agents working under the standards

- **STS-026** While an agent works in a consumer repository, the always-on block SHALL be present in
  its `AGENTS.md`, and the agent SHALL find each full standard at the path its skill names.

## Product capabilities: authoring standards

- **STS-027** The product SHALL include a meta-standard `standard-design.md` (prefix `STD`) that
  owns how a standard is written: anatomy, rule IDs, RFC 2119 keywords, Semantic Anchors, briefing,
  one owner per topic, lifecycle, and semantic versioning of standards.
- **STS-028** The `README.md` of the bundle SHALL keep only pointers to the meta-rules `STS-027`
  places in `standard-design.md`.
- **STS-029** The product SHALL include a skill `s-standard-design` that guides creating a standard
  through brief or concept, outline or architecture, rules, integrate, and verify.
- **STS-030** When an owner runs `new-standard <name>` (planned), the tool SHALL create a standard
  file with the required anatomy, register its prefix, and exit 1 if the name or prefix already
  exists.
- **STS-031** When a rule changes, the owner SHALL change the rule's text, its briefing, and its ID
  per the stability rules, then run `sync`; a rule with new intent gets a new ID, and a removed rule
  is listed as retired with a reason or successor.

## Product capabilities: releasing

- **STS-032** The product SHALL list every release in `CHANGELOG.md` (*Keep a Changelog*) and tag it
  `vX.Y.Z`.
- **STS-033** A rule change SHALL raise at least the minor version; a rule that products must newly
  act on, or a renamed file, SHALL raise the major version.
- **STS-034** The product SHALL merge only with the owner's approval (`approval.mode = "owner"`),
  after `sync --check`, `check-specs`, and the tests pass locally.
- **STS-035** The standards text SHALL be public-safe: no internal strategy, customers, private
  repository names, or internal decision IDs.

## Product capabilities: bootstrapping another bundle

- **STS-036** The product SHALL provide a procedure and a command `new-bundle <dir>` (planned) that
  creates a bare bundle for another domain or organisation: conventions, ID scheme, the generator
  and checker, and baseline standards (specification chain, Git, verification) as defaults.
- **STS-037** A bundle created by `new-bundle` SHALL pass its own `sync --check` and `check` without
  edits and contain no projectious.work branding other than attribution and licences.
- **STS-038** Where the new bundle drops a baseline standard, the tool SHALL fail the check if
  another standard still references its IDs.

## Security and data

- **Surfaces and trust boundaries:** the tool reads local files and git metadata and writes only
  inside the target repository; it opens no network connection or listener. Trusted: the checked-out
  release tag. Untrusted: repository content (`standards.toml`, `SPEC.toml`, Markdown), parsed and
  never executed. *STRIDE* threat model: architecture specification.
- **STS-039** The tool SHALL NOT evaluate repository content, build subprocesses from it, or write
  outside the target repository root, including through symlinks; `--base` values SHALL NOT be read
  as options.
- **Data:** standards text, the `.standards/` copy, `lock.json` (version, commit, SHA-256 hashes),
  generated skills, the `AGENTS.md` block. Class: public. A consumer's `standards.toml` and `docs/`
  keep that repository's class (`repository.classification`).
- **STS-040** The tool SHALL NOT transmit, log, or store file content outside the target repository.
- **Retention and deletion:** no store beyond repository files; git history and release tags are the
  retention, deletion is a repository operation.
- **Secrets:** none needed to install, sync, or check; releases use the owner's git credentials,
  never stored by the tool.
- **STS-041** The standards text and the tool SHALL contain no secret, credential, token, or private
  host name.
- **Authentication and authorization:** none in the product; git-host write access and the owner's
  merge approval (`GIT-058`) are the only control. No tenants.
- **Cryptography:** SHA-256 only, for `lock.json` and `FREEZE.sha256` (`SDC-018`, hashing row); no
  encryption, signatures, or keys.
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no network); `SDC-020`, `SDC-021` (no
  confidential data or keys at rest); `SEC-` rules on sessions, CORS, headers (no served surface);
  `OPS-` rules (no deployed instance).