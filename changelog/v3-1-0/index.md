# v3.1.0

> Minor release: ideas intake, the meta-standard with authoring tools, and diagram rules with the s-architecture-diagram skill.


Minor release: ideas intake, the meta-standard with authoring tools, and
diagram rules with the `s-architecture-diagram` skill.

## Added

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

## Changed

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


[GitHub release v3.1.0](https://github.com/projectious-work/standards/releases/tag/v3.1.0)


---
Source: https://projectious-work.github.io/standards/changelog/v3-1-0/index.md
