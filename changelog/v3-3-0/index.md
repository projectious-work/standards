# v3.3.0

> Minor release: the placeholder scan also covers the bundle manifest, so a release fails while a value in standards/bundle.toml is undecided.


Minor release: the placeholder scan also covers the bundle manifest, so a
release fails while a value in `standards/bundle.toml` is undecided.

## Changed

- The placeholder scan also covers the strings of `standards/bundle.toml`:
  `sync --check` and `check` list an undecided `bundle.source` or skill
  description as an open item, and `sync --check --release` fails on it
  (`STD-016`). A bundle made by `new-bundle` has one more open item, its
  source. `new-standard` and `new-bundle` escape `{{` of `--title` and
  `--owner` in TOML, so that user text is never an open item. Roadmap: RM-6.
  Spec: standards-architecture@v3, standards-authoring@v3.


[GitHub release v3.3.0](https://github.com/projectious-work/standards/releases/tag/v3.3.0)


---
Source: https://projectious-work.github.io/standards/changelog/v3-3-0/index.md
