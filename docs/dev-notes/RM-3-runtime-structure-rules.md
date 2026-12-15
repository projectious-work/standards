# RM-3 Runtime-structure and measure-first rules

## 2026-12-13 Rules written

- **Roadmap item:** RM-3, `in_progress`, target 3.2.0. Readers: maintainers
  of the standards and agents that design or review code. Idea:
  `docs/ideas/2026-12-13-runtime-structure-patterns.md`.
- **Scope:** sections `## Runtime structure` (`ARC-060` to `ARC-065`) and
  `## Performance` (`ARC-066` to `ARC-068`) in the architecture standard;
  the `s-architecture` description names state machines, queues, and
  performance; the briefing names explicit dependencies, state machines,
  bounded queues, and measuring first.
- **Decisions:**
  - Owner: no standard owned performance, and the topics shape code, so
    both sections go to `ARC` (one owner) instead of `PRF`, which selects
    rules by profile.
  - A direct standards change through `s-standard-design`, like RM-1, so no
    specification (`specs: []`).
  - *Game Programming Patterns* is CC BY-NC-ND 4.0: the rules are our own
    words and the book is linked, never adapted. Prototype, Subclass
    Sandbox, Flyweight, and Update Method were left out as general rules.
  - `ARC-064` (commands) applies only to products that offer undo, redo,
    replay, or history; a general rule would force command objects on every
    service.
  - Anchors checked against the pinned catalog: *Finite State Machine*,
    *GoF-Singleton Pattern*, *GoF-Observer Pattern*, *GoF-Command Pattern*,
    *Quality Attribute Scenario*, *ISO/IEC 25010*.
- **Briefing:** six lines; "Rule of Three" left the briefing and stays in
  `ARC-017`.
- **Consequences:** new obligations for consuming repositories, without
  breaking changes; existing code that uses a service locator or unbounded
  queues is migrated when touched (`ARC-029`).
- **Follow-up:** RM-4 (decision skill) reviews these rules in Review mode;
  RM-5 (real-time overlay) builds on them.

## 2026-12-15 Released in v3.2.0

- Status `released`, release v3.2.0. Verification at the release commit:
  `sync --check --release --base v3.1.0` exit 0, `check-specs` ok, unit
  tests 280 OK (2 skipped), always-on words 970 of 1,100.
