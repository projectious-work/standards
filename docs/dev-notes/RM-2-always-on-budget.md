# RM-2 Always-on budget of 1,100 words

## 2026-12-15 Released in v3.2.0

- **Roadmap item:** RM-2, released in v3.2.0. Readers: maintainers of the
  standards and of bundles made with `new-bundle`.
- **Scope:** `limits.always_on_words` rises from 950 to 1,100 in
  `standards/bundle.toml`. Specifications: `standards@v2` (`STS-015`),
  `standards-architecture@v2` (`STA-009`, `STA-047`), and
  `standards-authoring@v2` (`SAU-018`, `SAU-072`, `SAU-074`), each changing
  only the cap.
- **Decisions:** the owner chose to raise the cap rather than fold new
  rules into existing skills, so that new procedure skills can be
  described. v3.1.0 used 934 of 950 words; v3.2.0 uses 970 of 1,100.
- **Tests:** the cap tests check 1,100; unit tests 280 OK (2 skipped).
- **Consequences:** additive; every bundle that met 950 meets 1,100. No
  migration.
