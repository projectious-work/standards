# projectious.work company standards

Engineering and agent-operation standards of projectious.work, vendored from
<https://github.com/projectious-work/standards>. Each file is one standard; its
`## Agent briefing` is the short binding summary.

Do not edit this directory in a consuming repository. Change a standard
upstream, release it, and reinstall; `python3 .standards/standards.py check`
reports local edits and drift. The exact version is recorded in `lock.json`.

## License and attribution

- Standards text: © projectious.work, licensed under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- `standards.py`: MIT License, © projectious.work.
- `sources/i-have-adhd/`: third-party, MIT License, © 2026 Ayoub Ghriss; see
  its `LICENSE` and `UPSTREAM.md`. `agent-communication.md` adapts it.

## Conventions

- Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/b297e1b84b6d8f72db99700f8cde033fdb387d03),
  pinned to catalog commit `b297e1b` (2026-11-29): the canonical meaning
  applies, and a standard states only where the company deviates. Adopting a
  later catalog revision is a standards change. A standard MAY use the short form of
  a catalog title (for example *Hexagonal Architecture* for "Hexagonal
  Architecture (Ports & Adapters)") when the short form is unambiguous.
- MUST, MUST NOT, SHOULD, and MAY are used as in RFC 2119; lowercase forms are
  ordinary prose.
- Each standard ends with an `## Agent briefing`, the binding summary loaded
  into agent context: at most six lines, except the always-on communication
  briefing. Briefing, skill, and full standard form three levels of
  *Progressive Disclosure* (`ABL-020`).
- Each topic has one owning standard (*MECE Principle*); other standards
  refer to it instead of restating it (*DRY (Don't Repeat Yourself)*).
- The standards are self-sufficient: the rules, the generated `s-*` skills,
  and the scripts depend on no external process tool or agent framework. A
  repository MAY use such tools in addition; a standard never requires one.
- Every normative rule has a stable rule ID; see [Rule IDs](#rule-ids).
- Repository-specific choices (profiles, languages, writing language, merge
  approval mode, ticket system, agent settings) are declared in the
  repository's `standards.toml`; see the
  [application profiles standard](application-profiles.md) and
  [`schemas/repository-settings-v1.schema.json`](schemas/repository-settings-v1.schema.json).

## Rule IDs

Rule IDs let reviews, findings, exceptions, and control mappings cite one
rule exactly.

- Format: `<PREFIX>-<NNN>`, for example `SEC-004`; language guides use
  `LNG-<LANG>-<NNN>`, for example `LNG-PY-012`. `NNN` has three digits.
- Definition: the ID in bold at the start of the rule's list item, paragraph,
  or the `ID` column of a rule table, for example
  `- **SEC-004** Validate untrusted input where it enters.` Each ID is defined
  exactly once in the bundle, in the file that owns its prefix.
- Reference: the ID in code format, for example `` `SEC-004` ``. Every
  reference resolves to a defined or retired ID.
- What gets an ID: every normative statement of a standard, wherever it
  stands, including a binding sentence in `## Purpose and scope`. Descriptive
  text, informative examples, references, and the `## Agent briefing` carry no
  IDs. One ID covers one decision.
- Stability: IDs are assigned in reading order when a standard is first
  numbered and are never renumbered or reused. A rule keeps its ID while its
  intent is unchanged; a rule with a new intent gets a new ID. A removed rule
  is listed under `## Retired rules` in its standard as
  `- SEC-014: retired in vX.Y.Z; <reason or successor ID>`.
- Renaming: a rule whose ID changes for a reason other than retirement (for
  example IDs that predate this convention) lists the old IDs in a
  `## Former rule IDs` table (`Former ID | Rule ID`); references to former IDs
  stay resolvable.
- The checker verifies format, uniqueness, prefixes, and references:
  `python3 .standards/standards.py check` in a consuming repository, and
  `python3 scripts/standards.py sync --check` in the standards repository.

| File | Prefix |
|---|---|
| `agent-building.md` | `ABL` |
| `agent-communication.md` | `COM` |
| `agent-execution-budget.md` | `BUD` |
| `agent-native-product-interfaces.md` | `ANI` |
| `agent-use.md` | `AUS` |
| `ai-agent-accessibility-and-generative-discovery.md` | `AIA` |
| `application-configuration.md` | `CFG` |
| `application-output-logging-and-evidence.md` | `LOG` |
| `application-profiles.md` | `PRF` |
| `application-security.md` | `SEC` |
| `command-line-interface-design.md` | `CLI` |
| `compatibility-and-machine-interfaces.md` | `CMP` |
| `git-branching-and-releases.md` | `GIT` |
| `host-gated-release-conformance.md` | `HGC` |
| `human-controlled-host-phase-execution.md` | `HCP` |
| `iso-27001-control-mapping.md` | `ISO` |
| `language-guides.md` | `LNG` |
| `languages/<language>.md` | `LNG-<LANG>` (see `language-guides.md`) |
| `migrations.md` | `MIG` |
| `open-source-documentation-strategy.md` | `DOC` |
| `operations-and-deployment.md` | `OPS` |
| `product-roadmap-and-development-evidence.md` | `RMP` |
| `refactoring.md` | `REF` |
| `repository-documentation.md` | `RDO` |
| `secrets-data-and-cryptography.md` | `SDC` |
| `security-testing.md` | `SCT` |
| `software-architecture-and-code-design.md` | `ARC` |
| `software-supply-chain.md` | `SSC` |
| `software-verification-and-release-engineering.md` | `VER` |
| `spec-driven-development-cycle.md` | `SDD` |
| `specification-layout-and-lifecycle.md` | `SPL` |
| `user-interface-design.md` | `UID` |
| `working-agreement.md` | `WRK` |
