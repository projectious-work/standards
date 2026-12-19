# RM-6 Open placeholders in the bundle manifest

## 2026-12-19 Released in v3.3.0

- **Roadmap item:** RM-6, released in v3.3.0. Readers: maintainers of the
  standards and of bundles made with `new-bundle`.
- **Scope:** the placeholder scan of `scripts/standards.py` also covers the
  strings of `standards/bundle.toml`; `STD-016` says so. Specifications:
  `standards-architecture@v3` (`STA-029`, `STA-030`, `STA-053`) and
  `standards-authoring@v3` (`SAU-035`, `SAU-048`, `SAU-052`, `SAU-053`,
  `SAU-055`).
- **Decisions:** only quoted TOML strings are scanned, so an example in a
  comment is no open item. `new-standard` and `new-bundle` escape `{{` of
  `--title` and `--owner`, so that user text never reads as a placeholder.
- **Tests:** at the release commit, `sync --check --release --base v3.2.0`
  exit 0, `check-specs` ok, unit tests 283 OK (2 skipped), always-on words
  970 of 1,100.
- **Consequences:** a bundle whose `bundle.source` or skill description is
  undecided now fails `sync --check --release`. No migration.
- **Follow-up:** whether other generated files need the same scan stays an
  open question of the idea
  (`docs/ideas/2026-12-08-placeholders-in-bundle-manifest.md`).
