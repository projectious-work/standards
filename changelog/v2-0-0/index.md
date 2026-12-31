# v2.0.0

> All changes of version v2.0.0.


## Added

- `standards/specification-layout-and-lifecycle.md`: every feature has a
  specification in self-sufficient `spec/<slug>/vN/` directories (`SPEC.toml`,
  EARS requirements, interface catalog, journeys); freezing by owner
  approval, `FREEZE.sha256`, squash merge, and tag `spec/<slug>/vN`; frozen
  versions are never edited or deleted.
- `standards.py check-specs [--base <ref>]` validates layout, freeze hashes,
  tags, `CHANGES.md`, and immutability.
- Roadmap field `specs` (`<slug>@vN`).

## Changed

- **Breaking:** the spec-driven cycle freezes specification versions per
  feature instead of a phase contract; a phase references its features'
  specifications.
- **Breaking:** spec branches are always versioned: `spec/[<issue>-]<slug>-vN`.
- The small-change path freezes the next specification version first.


[GitHub release v2.0.0](https://github.com/projectious-work/standards/releases/tag/v2.0.0)


---
Source: https://projectious-work.github.io/standards/changelog/v2-0-0/index.md
