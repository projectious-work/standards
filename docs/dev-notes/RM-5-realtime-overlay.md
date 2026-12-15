# RM-5 Real-time overlay for games and simulations

## 2026-12-15 Overlay and standard written

- **Roadmap item:** RM-5, `in_progress`, target moved from 3.3.0 to 3.2.0
  by the owner. Readers: maintainers of the standards and agents that build
  games or simulations. Idea:
  `docs/ideas/2026-12-13-runtime-structure-patterns.md` (tier 3).
- **Scope:** overlay `realtime` (`PRF-037`, `PRF-038`) with its value in
  `schemas/repository-settings-v1.schema.json`; new standard
  `realtime-simulation.md` (`RTS-001` to `RTS-020`), read on demand by
  `s-architecture`; a simulation-core row and note in the style catalogue
  (`ASD-007`); a link from the runtime-structure section of `ARC`.
- **Decisions:**
  - An overlay, not a profile: a game is a `ui` client, a `service` server,
    or a `library` engine; the loop is what they share (`PRF-037`).
  - Name `realtime`, the open question of the idea.
  - On demand, not a skill of its own: no always-on words, and the
    standard is needed only in repositories with the overlay. A skill can
    follow if agents miss it.
  - Engine-owned loops are covered by `RTS-007` rather than forbidding
    engines.
  - The schema gains an enum value: an additive change, so existing
    `standards.toml` files stay valid. The frozen specifications name the
    schema file, not its values.
  - Sources cited, not adapted: Nystrom (CC BY-NC-ND 4.0) and Fiedler,
    "Fix Your Timestep!".
  - A direct standards change through `s-standard-design` (`specs: []`).
- **Follow-up:** calibrate the simulation-core ratings with the first game
  repository.

## 2026-12-15 Released in v3.2.0

- Status `released`, release v3.2.0. Verification at the release commit:
  `sync --check --release --base v3.1.0` exit 0, `check-specs` ok, unit
  tests 280 OK (2 skipped), always-on words 970 of 1,100.
