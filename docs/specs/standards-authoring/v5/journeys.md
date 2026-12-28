# standards-authoring: acceptance journeys (feature, v5)

Each journey is observable and cites requirement IDs; case, message, and placement ids are in
`interfaces.toml`. Run them in a temporary copy of the repository (source mode) unless a step says
otherwise. Journeys of `standards@v11` and `standards-architecture@v15` stay valid.

## U1 Manifest drives the generator

1. `sync --check` exits 0; the manifest has the three always-on entries and at least the skill groups and
   procedures of release v3.0.0 (`SAU-011`).
2. Delete `standards/bundle.toml`: `sync --check` exits 1 with `file not found`; `check-specs`
   still exits 0 (`SAU-009`).
3. Apply each `manifest_case` `m01` to `m14` in turn: exit 1, a finding for `standards/bundle.toml`
   starting with the key path (`SAU-008`).
4. Add a skill whose file is missing, rename a skill to `git`, duplicate a skill name, list a file in
   two skills: exit 1, one cause phrase each (`SAU-010`).
5. Set `limits.always_on_words` to the counted number: exit 0; to one less: exit 1 (`SAU-012`).
6. `grep` the script for the company name, the source URL, a skill name: no match; `projectious`
   only in the leading SPDX and copyright comments (`SAU-005`).
7. Golden test: the v3.0.0 standards with the v3.0.0 manifest generate the v3.0.0 files byte for
   byte (`SAU-014`).

## U2 Meta-standard and procedure skill

1. `standards/standard-design.md` has the eleven `##` sections in order and its rules carry `STD`
   IDs; the README prefix table has the `STD` row (`SAU-015`).
2. The `Conventions` and `Rule IDs` sections of `standards/README.md` hold only pointers
   (`SAU-016`).
3. `grep -ic projectious standards/standard-design.md` prints 0 (`SAU-017`).
4. `sync`: `.agents/skills/s-standard-design/SKILL.md` and its link exist; the skill lists five steps
   in order (`SAU-018`).
5. The first step names the ideas folder, `docs/ideas/`, status `open`, adoption, the roadmap item,
   and "before"; the file contains no `RMP-` text (`SAU-019`).
6. The `layout` rule names path, file-name pattern, required fields, lifecycle, and validation
   (`SAU-020`); the kinds table equals the catalog (`SAU-021`).

## U3 Add a standard of each kind

1. `new-standard --file release-notes.md --prefix RLN --kind process --title "Release notes" --skill
   s-release-engineering`: exit 0, stdout as the catalog says (`SAU-028`, `SAU-034`).
2. The file has the process sections; the README row sits between `refactoring.md` and
   `repository-documentation.md`; the manifest diff is placement `skill-existing`
   (`SAU-030`, `SAU-031`, `SAU-032`).
3. `sync --check` exits 0 with an open item for the file on stderr; `sync` prints no `write:` line
   (`SAU-034`, `SAU-053`).
4. Repeat the command: exit 1 `file exists`, nothing changed (`SAU-037`).
5. Run cases `c01` to `c24`: each exit code and message as listed, tree unchanged (`SAU-028`,
   `SAU-029`).
6. For each of the seven kinds run `new-standard` and `sync --check`: exit 0; `sync --check
   --release` exit 1 (`SAU-026`).
7. Run the placements `skill-new`, `on-demand-new-key`, `on-demand-existing-key`, `always-on`,
   `language`: each manifest diff and README row as listed (`SAU-031`, `SAU-032`).
8. `--title 'A "B" {{decide: x}}'`: heading escaped, no open item from it (`SAU-035`).
9. `standards/languages` a symlink to an outside directory: exit 1, outside directory unchanged
   (`SAU-036`).

## U4 Create the standard for a managed folder (the ideas chain)

1. Follow `s-standard-design` for a new standard `docs-ideas-intake.md` of kind `layout`: step 1
   looks in `docs/ideas/`, finds none, records `docs/ideas/2026-12-08-ideas-intake.md` with
   `status: open`, then adopts it with a roadmap item before the next step (`SAU-019`).
2. `new-standard --file ideas-intake.md --prefix IDE --kind layout --title "Ideas intake" --skill
   s-roadmap`: the file has `Folder:`, `Required fields:`, `Lifecycle:` under `## Layout`,
   `File-name pattern:` under `## Names`, `Checked by:` under `## Validation` (`SAU-027`).
3. `sync --check` exits 0 with open items; resolving them and running `sync --check --release`
   exits 0 (`SAU-054`).
4. Put a malformed file in `docs/ideas/`: `sync --check` and `check-specs` are unchanged
   (`SAU-077`).

## U5 Bootstrap a bundle

1. `new-bundle /tmp/acme --name acme-co --owner "Acme Ltd"`: exit 0, the file list of the catalog,
   `created:` lines sorted, the `next steps:` block (`SAU-039`).
2. In `/tmp/acme` (not a git repository): `sync --check` exits 0, one open item per placeholder;
   after `git init` the same; a copy elsewhere the same (`SAU-048`).
3. `cmp` of `standard-design.md`, `scripts/standards.py`, `LICENSE-CODE`, and the seven kind
   templates with the source files: identical (`SAU-042`).
4. `grep -ril projectious /tmp/acme`: `ATTRIBUTION.md`, `LICENSE-CODE`, and the leading comments of
   `scripts/standards.py` only (`STA-025`).
5. The manifest has marker `ACME_CO_STANDARDS`, title `Standards of Acme Ltd`, and the procedure
   `s-standard-design` (`SAU-040`).
6. `standards/specification-chain.md` has `### Ideas` with `SPC-006` to `SPC-010` and the four
   placeholders; it names no `docs/ideas/` outside suggested values; `/tmp/acme` has no `docs/`
   (`SAU-046`, `SAU-077`).
7. `sync --check --release`: exit 1, one `error:` per placeholder; resolve them all: exit 0
   (`SAU-054`).
8. Cases `c25` to `c34` on `new-bundle`: exit codes and messages as listed, nothing written
   (`SAU-038`, `SAU-050`).
9. In `/tmp/acme`: `new-standard --file release-notes.md --prefix RLN --kind process --title
   "Release notes" --skill s-git-and-releases` exits 0 and `sync --check` exits 0 (`SAU-049`).
10. Remove `verification.md` and its manifest group while `git-and-releases.md` cites `VER-001`:
    `sync --check` exits 1 with a `lint.rule-ids` finding for `standards/git-and-releases.md`
    (`SAU-047`, `SAU-064`).
11. Run `new-bundle` twice on the same directory: second run exit 1 `directory is not empty`
    (`SAU-038`).

## U6 Release gate and lints

1. `sync --check` with two open placeholders: exit 0, two warnings on stderr; `--release`: exit 1,
   two `error:` lines on stdout, no warnings (`SAU-053`, `SAU-054`).
2. Copy a standard without registering it: `lint.unlisted-standard` (`SAU-056`). Write `(s-nothing)`
   in a description: `lint.skill-ref` (`SAU-057`). Rename `## Purpose and scope`:
   `lint.purpose-section` (`SAU-058`). Add `*term*` in prose without the anchor line:
   `lint.anchor-line`; in a code span: no finding (`SAU-059`).
3. Change `standards/README.md` only; `sync --check --base main`: exit 1 `lint.changelog`
   (`SAU-062`). Touch the changelog: exit 0.
4. Delete a rule and its ID; `--base main`: exit 1 `lint.vanished-id`; list it as retired: exit 0
   (`SAU-061`).
5. Entry for `SEC-004` in `git-branching-and-releases.md`: `lint.retired-owner` (`SAU-063`).
6. `--base no-such-ref`: exit 1 names the ref; no `--base`: base checks skipped; `--base
   --upload-pack=x`: exit 1, same cause (`SAU-060`). Cases `c38` to `c43` as listed.
7. A placeholder in `standards/sources/x.md` and in a code span: no open item; a 2 MB file with a
   placeholder: skipped, exit 0 (`STA-029`, `SAU-055`).
8. A placeholder in a skill description of `standards/bundle.toml`: one open item with the file and
   its line; `--release`: exit 1; the same text in a comment: no open item (`STA-029`, `SAU-053` to `SAU-055`).

## U7 Consumer install and check

1. In a clone tagged for the test, `install <repo>`: `.standards/bundle.toml` and
   `.standards/schemas/bundle-v1.schema.json` exist and are in `lock.json`; `.standards/templates`
   does not exist (`SAU-013`, `SAU-024`, `SAU-066`).
2. Rename the source checkout; `.standards/standards.py check` exits 0 and prints
   `Company standards <version>: ok (<counts>)` (`SAU-013`, `SAU-068`, `SAU-078`).
3. Edit `.standards/bundle.toml`: exit 1 `modified: .standards/bundle.toml` (`SAU-013`).
4. `.standards/standards.py new-standard ...` and `new-bundle ...`: exit 2, nothing written; `--help`
   lacks both (`SAU-003`, cases `c35`, `c36`).
5. Run `sync` twice: the second prints no action; remove a skill from a copy of the manifest, run
   `sync` in source mode: its directory and link are removed (`SAU-067`).
6. `sync --release` in consumer mode: exit 2 (`SAU-060`).
7. `sync --check` in the source repository ends with `standards: ok (<counts>)`; after a rule ID is
   broken it ends with `standards: FAILED (<counts>)` and exits 1 (`SAU-078`).
8. `check-specs` without `docs/specs/`: exit 0 and the reason on the last line; with an empty
   `docs/specs/`: exit 1 (`SAU-069`, `SAU-079`).

## U8 Determinism and containment

1. Run each of U3 step 1 and U5 step 1 twice, also with `LC_ALL=C` and `LC_ALL=de_DE.UTF-8`:
   `diff -r` of the results is empty; no date or absolute path in a generated file (`SAU-004`).
2. With `subprocess` replaced by a function that raises, `new-standard` and `new-bundle` exit 0
   (`SAU-002`).
3. AST scan of the script: stdlib only, no network module, no `eval`, `exec`, `pickle`,
   `shell=True` (`SAU-002`).
4. With the network disabled, U1 to U7 behave the same (`SAU-002`).

## U9 The company bundle

1. `sync --check --release --base v3.0.0` exits 0 without an open item; the count of always-on words is at most
   1,100 (`SAU-072`).
2. `python3 -m unittest discover -s scripts/tests` exits 0, also without a network (`SAU-076`).

## Verification

The journeys above are the acceptance tests. Unit tests cover each case, message, and check (`SAU-076`). That
`AGENTS.md` holds no meta-rule outside the generated block (`SAU-016`) is read by a person.

| Requirements | Method | Proof |
|---|---|---|
| `SAU-005`, `SAU-008`, `SAU-009`, `SAU-010`, `SAU-011`, `SAU-012`, `SAU-014` | test | U1 |
| `SAU-015`, `SAU-016`, `SAU-017`, `SAU-018`, `SAU-020`, `SAU-021` | test | U2 |
| `SAU-019` | test | U2, U4 |
| `SAU-026`, `SAU-028`, `SAU-029`, `SAU-030`, `SAU-031`, `SAU-032`, `SAU-034`, `SAU-035`, `SAU-036`, `SAU-037` | test | U3 |
| `SAU-053` | test | U3, U6 |
| `SAU-027` | test | U4 |
| `SAU-077` | test | U4, U5 |
| `SAU-054` | test | U4, U5, U6 |
| `SAU-038`, `SAU-039`, `SAU-040`, `SAU-042`, `SAU-046`, `SAU-047`, `SAU-048`, `SAU-049`, `SAU-050`, `SAU-064` | test | U5 |
| `SAU-055`, `SAU-056`, `SAU-057`, `SAU-058`, `SAU-059`, `SAU-061`, `SAU-062`, `SAU-063` | test | U6 |
| `SAU-060` | test | U6, U7 |
| `SAU-003`, `SAU-013`, `SAU-024`, `SAU-066`, `SAU-067`, `SAU-068`, `SAU-069`, `SAU-078`, `SAU-079` | test | U7 |
| `SAU-002`, `SAU-004` | test | U8 |
| `SAU-072`, `SAU-076` | test | U9 |
| `SAU-007`, `SAU-022`, `SAU-023`, `SAU-025`, `SAU-033`, `SAU-041`, `SAU-043`, `SAU-045`, `SAU-051`, `SAU-065` | test | unit tests, each named in its docstring |
