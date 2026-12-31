# About the standards

> Rule IDs, their prefixes, conventions, and licences.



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

## Using the standards

- The standards are self-sufficient: the rules, the generated `s-*` skills,
  and the scripts depend on no external process tool or agent framework. A
  repository MAY use such tools in addition; a standard never requires one.
- Repository-specific choices (profiles, languages, writing language, merge
  approval mode, ticket system, agent settings) are declared in the
  repository's `standards.toml`; see the
  [application profiles standard](/rules/application-profiles/) and
  [`schemas/repository-settings-v1.schema.json`](https://github.com/projectious-work/standards/blob/v5.5.0/standards/schemas/repository-settings-v1.schema.json).

## Conventions

How standards are written is owned by the [standard design standard](/rules/standard-design/).

- Semantic Anchors (terms in italics) and the pinned catalog commit:
  [standard-design.md](/rules/standard-design/#semantic-anchors).
- RFC 2119 keywords: [standard-design.md](/rules/standard-design/#normative-language).
- Agent briefings and generated skills:
  [standard-design.md](/rules/standard-design/#agent-briefings).
- One owner per topic: [standard-design.md](/rules/standard-design/#one-owner-per-topic).
- Kinds of standards and how to write one:
  [standard-design.md](/rules/standard-design/#kinds-of-standards).

## Rule IDs

Rule format, definition, stability, retirement, and renaming:
[standard-design.md](/rules/standard-design/#rule-ids). The prefix of each
standard is listed here.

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
| `architecture-style-decisions.md` | `ASD` |
| `command-line-interface-design.md` | `CLI` |
| `compatibility-and-machine-interfaces.md` | `CMP` |
| `eu-obligations.md` | `EUO` |
| `evidence-led-work.md` | `EVD` |
| `git-branching-and-releases.md` | `GIT` |
| `host-gated-release-conformance.md` | `HGC` |
| `html-result-pages.md` | `HTM` |
| `human-controlled-host-phase-execution.md` | `HCP` |
| `iso-27001-control-mapping.md` | `ISO` |
| `language-guides.md` | `LNG` |
| `languages/<language>.md` | `LNG-<LANG>` (see `language-guides.md`) |
| `model-routing.md` | `MRT` |
| `open-source-documentation-strategy.md` | `DOC` |
| `operations-and-deployment.md` | `OPS` |
| `product-roadmap-and-development-evidence.md` | `RMP` |
| `realtime-simulation.md` | `RTS` |
| `refactoring.md` | `REF` |
| `repository-documentation.md` | `RDO` |
| `secrets-data-and-cryptography.md` | `SDC` |
| `security-testing.md` | `SCT` |
| `software-architecture-and-code-design.md` | `ARC` |
| `software-supply-chain.md` | `SSC` |
| `software-verification-and-release-engineering.md` | `VER` |
| `spec-driven-development-cycle.md` | `SDD` |
| `specification-layout-and-lifecycle.md` | `SPL` |
| `standard-design.md` | `STD` |
| `user-interface-design.md` | `UID` |
| `working-agreement.md` | `WRK` |


---
Source: https://projectious-work.github.io/standards/rules/about/index.md
