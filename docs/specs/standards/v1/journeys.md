# standards: acceptance journeys (concept, v1)

Each journey is observable; the cited requirements make it testable.

## J1 Adopt the bundle in a repository

1. Clone a release tag and run `standards.py install <repo>` (`STS-004`, `STS-016`).
2. Observe `.standards/`, `lock.json`, `s-*` skills with symlinks, and the `AGENTS.md` block;
   text outside the markers is unchanged (`STS-016`, `STS-020`).
3. Add `standards.toml`; `check` exits 0 (`STS-021`, `STS-022`).
4. Install from an untagged state: refused without `--allow-unreleased` (`STS-017`).

## J2 Upgrade

1. Rerun `install` from a newer tag (`STS-018`).
2. `lock.json` shows the new version; old `standard-*` skills are gone; `sync --check` exits 0
   (`STS-018`, `STS-019`).
3. Read `CHANGELOG.md` for breaking items before merging (`STS-032`, `STS-033`).

## J3 Check a repository

1. Edit a file in `.standards/`: `check` exits 1 and names the file (`STS-021`, `STS-024`).
2. Break a `standards.toml` value: `check` exits 1 naming the key (`STS-022`).
3. Remove `## Security and data` from a spec: `check-specs` exits 1 (`STS-023`).
4. Run with a bad option: exit 2 (`STS-024`).

## J4 An agent works under the standards

1. The agent opens the repository; the always-on block is in `AGENTS.md` (`STS-026`, `STS-015`).
2. A task matches a skill description; the skill loads and names the full standard (`STS-026`).
3. The agent cites a rule by ID in a review; the ID resolves in the bundle (`STS-011`).
4. The tool run by the agent writes nothing outside the repository (`STS-039`, `STS-040`).

## J5 The owner adds a new standard

1. Load `s-standard-design`; follow brief, outline, rules, integrate, verify (`STS-029`).
2. Run `new-standard <name>` (planned): file, prefix registered, briefing stub (`STS-030`).
3. Write rules with IDs and a briefing of at most six lines (`STS-011`, `STS-013`, `STS-027`).
4. `sync`, then `sync --check` exits 0 (`STS-019`); the new skill exists.

## J6 The owner changes or retires a rule

1. Change the rule text and briefing; keep the ID if the intent is unchanged (`STS-031`).
2. Retire a rule: list it under retired rules with reason; its references still resolve (`STS-011`,
   `STS-031`).
3. A reference to an undefined ID makes `check` exit 1 (`STS-011`).
4. Record the change in `CHANGELOG.md` with the version bump (`STS-033`).

## J7 The owner releases

1. `sync --check`, `check-specs`, and the unit tests pass locally; no CI is involved (`STS-010`,
   `STS-034`).
2. The owner approves the merge (`STS-034`).
3. Choose the version: minor for a rule change, major for a rule products must newly act on
   (`STS-033`).
4. Tag `vX.Y.Z` with a matching `CHANGELOG.md` section; the text is public-safe (`STS-032`, `STS-035`).

## J8 Bootstrap a bundle for another domain or organisation

1. Run `new-bundle <dir>` (planned) (`STS-036`).
2. In `<dir>`, `sync --check` and `check` exit 0 without edits; no projectious.work branding beyond
   attribution (`STS-037`).
3. Remove a baseline standard that is still referenced: the check exits 1 (`STS-038`).
4. Add a first standard with `new-standard` (`STS-030`).
