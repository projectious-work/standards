# standards: overview (concept, v1)

Non-normative.

## Changes from v1

Only the always-on cap changes: `STS-015` and the always-on block in `interfaces.toml`. The owner decided on 2026-12-13 to
raise it from 950 to 1,100 words, so that new skills (first
`s-architecture-decision`, roadmap item RM-4) can be described; v3.1.0 used
934 of 950 words. No other requirement, interface, or journey changes. The
raise is a minor change to the bundle (release v3.2.0 or later): it adds
room, and no existing bundle that met 950 fails 1,100.

## Context

projectious.work runs many repositories worked on by people and AI agents. Rules kept per repository
drift, and agents cannot be briefed from a wiki. This product keeps the rules in one repository, as
Markdown with stable rule IDs, and delivers them as a pinned, vendored release: full standards
(authoritative), generated skills (on demand), and a small always-on block (always loaded).
The three levels follow *Progressive Disclosure*; the always-on cap protects agent context.

## Rationale

- **Stable rule IDs** make reviews, exceptions, and control mappings citable, and let a rule be
  retired without breaking references.
- **Vendoring a release** makes a repository's rules reproducible and auditable; upgrades are
  explicit reviewed changes.
- **Stdlib-only tool, no CI, no external process tool** keep the bundle installable anywhere and
  independent of any vendor; gates run locally (`VER-002`).
- **One owner per topic** (*MECE Principle*, *DRY*) keeps one place to change a rule.
- **A meta-standard and a bootstrap path** let the owner extend the bundle by its own rules and let
  others reuse the method without the company content.

## Boundaries

- MCP servers, tool catalogs, and marketplaces are separate products; the standards may state how
  to build or run them but never ship them.
- The product guides; it does not enforce policy at runtime, host anything, or replace review.
- Company strategy and customers are out of scope; the text is public.
- Architecture decisions (module layout, file formats beyond those public today, how `new-standard`
  and `new-bundle` work) belong to the architecture specification (`standards@v2` basis).

## Release level

Moving the README conventions into `STD` adds rule IDs but no new obligation for products: the
release is minor (v3.1.0).

## Decisions of 2026-12-06 reflected here

Always-on cap raised from 900 to 950 words; `standard-design.md` and `s-standard-design` added;
bundle bootstrapping in scope (standalone replacement with neutral skeletons, no layering); the repository follows concept, architecture, feature.
`scripts/standards.py` still enforces 900 words until the implementing feature lands.
