# standards-architecture: acceptance journeys (architecture, v19)

Each journey is observable and cites requirement IDs; catalog ids are in `interfaces.toml`.
Journeys of `standards@v15` (J1 to J19) stay valid; these add architecture-level checks.

## A1 Generator runs from the manifest

1. In the source repository, run `sync --check`: exit 0 (`STA-043`).
2. Compare `sync` output with the files of release v3.0.0: skills and block differ only in the version
   line and changed standards (`STA-011`).
3. Add a skill to `bundle.toml` with a missing file: exit 1, message names `standards/bundle.toml`
   and the key (`STA-007`, `STA-008`).
4. Remove the `s-` prefix of a skill name: exit 1 `lint.manifest` (`STA-008`).
5. Set `limits.always_on_words` to 100: exit 1 `lint.always-on-size` (`STA-009`).
6. `grep` `standards.py` for the company name, repository URL, and a skill name: no match (`STA-006`).

## A2 Consumer install, upgrade, check

1. `install <repo>` from a tag: `.standards/` holds `bundle.toml`, `lock.json` lists it (`STA-010`,
   `STA-041`).
2. `install` from an untagged HEAD, or a dirty checkout: exit 1, repository unchanged (`STA-042`).
3. `.standards/standards.py check`: exit 0; edit `bundle.toml` there: exit 1 `modified:` (`STA-044`).
4. `templates/` does not exist in `.standards/`, and `new-standard` there is a usage error, exit 2
   (`STA-003`, `STA-016`).
5. Run `sync` twice: the second prints no action (`STA-004`, `STA-043`).

## A3 Add a standard with new-standard

1. Run `new-standard --file release-notes.md --prefix RLN --kind process --title "Release notes"
   --skill s-release-engineering` (`STA-018`).
2. Observe the file with the process sections, the README row in sorted position, and the manifest
   entry (`STA-015`, `STA-018`).
3. The command prints the five manual steps (`STA-020`).
4. `sync --check`: exit 0 with `warning: open item:` lines (`STA-030`).
5. Repeat the command: exit 1, nothing changed (file exists). Use `--prefix SEC`: exit 1. Use
   `--prefix rln`: exit 1 (`STA-019`).
6. Run it with `--kind nonsense`: exit 1; omit `--title`: exit 2 (`STA-019`).

## A4 Release gate

1. `sync --check --release` with an open placeholder in a standard and one in a string
   of `standards/bundle.toml`: exit 1, one `error:` per placeholder (`STA-030`, `STA-031`).
2. Resolve all and rerun: exit 0 (`STA-031`).
3. Change a standard without touching `CHANGELOG.md`; `sync --check --base main`: exit 1
   `lint.changelog` (`STA-037`).
4. Delete a rule and its ID without a retired entry; `--base main`: exit 1 `lint.vanished-id`
   (`STA-036`); list it as retired: exit 0.
5. Put a retired entry for `SEC-004` in `git-branching-and-releases.md`: exit 1 `lint.retired-owner`
   (`STA-038`).
6. `--base no-such-ref`: exit 1 naming the ref; without `--base` those checks are skipped (`STA-039`).

## A5 Structural lints

1. Copy a standard into `standards/` without registering it: exit 1 `lint.unlisted-standard`
   (`STA-032`).
2. Write `(s-nothing)` in a skill description: exit 1 `lint.skill-ref` (`STA-033`).
3. Delete `## Purpose and scope` from a standard: exit 1 `lint.purpose-section` (`STA-034`).
4. Use `*term*` in a standard without the anchor line: exit 1 `lint.anchor-line`; the same text in a
   code span does not trigger it (`STA-035`).

## A6 Bootstrap a bundle

1. `new-bundle /tmp/acme --name acme --owner "Acme Ltd"`: exit 0, files as listed (`STA-022`).
2. In `/tmp/acme`: `sync --check` exits 0 with one open item per placeholder; `diff` of
   `standards/standard-design.md` with the source is empty (`STA-022`, `STA-024`).
3. `grep -ril projectious /tmp/acme` lists only `ATTRIBUTION.md`, `LICENSE-CODE`, and
   `scripts/standards.py` (`STA-025`).
4. Run `new-bundle` on `/tmp/acme` again: exit 1, nothing written; `--name Acme`: exit 1
   (`STA-023`).
5. In `/tmp/acme`, run `new-standard` for a new standard: works (`STA-018`).
6. Remove `verification.md` and its manifest entry while `git-and-releases.md` cites a `VER` ID: exit 1
   `lint.rule-ids` (`STA-027`).
7. `sync --check --release`: exit 1 until all placeholders are decided (`STA-031`).

## A7 Hostile input

1. A consumer `standards.toml` or Markdown contains shell text and `..` paths: the tool only parses
   them; no file outside the repository changes (`STA-050`, `STA-053`).
2. `.claude/skills/s-x` is a symlink pointing outside the repository: `sync` exits 1 with a `fix:`
   line (`STA-050`).
3. `--base --upload-pack=x` is treated as a ref name and fails to resolve, exit 1 (`STA-039`,
   `STA-053`).
4. `--title $'a\nb'`: exit 1 (`STA-053`).
5. With the network disabled, every command in A1 to A6 behaves the same (`STA-002`).

## A8 Build the tool from its module tree

1. `python3 scripts/build-standards.py --check`: exit 0; run the build twice: the file does not change
   (`STA-054`).
2. Change a module without building: `--check` exits 1 (`STA-054`).
3. Import a name past a package's public API, or let two packages import each other: exit 1, nothing
   written (`STA-055`).
4. `install` and `new-bundle`: the result holds `standards.py` and no `src/` (`STA-056`).

## A9 Module map of a repository

1. Without `architecture.modularization`, a broken `modules.toml` changes nothing (`STA-057`).
2. With `advanced` and no `modules.toml`: exit 1 `repo.module-map`; with a valid one: exit 0
   (`STA-057`).

## A10 Flag registry of a repository

1. Without `flags.toml`: no finding about flags (`STA-058`).
2. An entry without an owner: exit 1 `repo.flag-registry` (`STA-058`).
3. A complete entry with a past removal date: `check` and `sync --check --release` print
   `repo.flag-overdue` on stderr and exit 0 (`STA-058`).

## A11 Choice of models of a repository

1. Without `models.toml`, or in a bundle without `model-routing.toml`: no finding about models
   (`STA-059`, `STA-060`).
2. A route to a model that is not listed: exit 1 `repo.model-file` (`STA-059`).
3. A valid file with an old refresh date: `check` and `sync --check --release` print `repo.model-age` on
   stderr and exit 0 (`STA-059`).
4. With the network disabled, `model-charts` writes the same bytes twice, in both modes (`STA-061`).
5. The theme changes: `model-charts --check` exits 1 until the charts are drawn again (`STA-061`, `STA-071`).

## A12 Settings in force

1. A repository without tuned values: generated views are byte-identical to those without the feature
   (`STA-064`).
2. `config` in both modes, with the network disabled: one line per setting, no file written (`STA-063`).
3. A value weaker than its policy allows: `check` exits 1 `repo.setting-policy` (`STA-063`).
4. A tuned number: `check` exits 1 with a stale view until `sync` ran (`STA-064`).
5. A list entry whose rule does not exist: `sync --check` exits 1 `lint.setting-list` (`STA-062`).
6. A bundle made by `new-bundle`: its checks pass without the list (`STA-062`).

## A13 What depends on a rule

1. `impact` with a rule ID in both modes, with the network disabled: a list and the number of files
   searched, no file written (`STA-065`).
2. A new file that cites the rule, not yet committed: it appears in the list (`STA-065`).
3. A generated skill that repeats the rule: it is named as a skill, not as a file (`STA-065`).

## A14 A readable contract

1. `spec-page` with two versions in both modes, with the network disabled: one HTML document with the
   summaries first, no file written (`STA-066`).
2. A draft without `summary.md`: `check-specs` exits 1 `specs.summary`; without a required view:
   `specs.views`. A version frozen at the base: no finding (`STA-067`).
3. A requirement with HTML, a drawing with HTML in a name, and an SVG with a script: the page shows them and runs
   nothing (`STA-068`).
4. A version answers a question of the rulebook with yes: the page has the part, and without its content `check-specs`
   exits 1 `specs.summary` or `specs.views` (`STA-067`, `STA-069`). In a bundle whose rulebook has another wording for
   the question, the page shows that wording; in one without a rulebook, `spec-page` says so (`STA-069`).
5. A drawing becomes a picture without a browser and without a network; one with two boxes on one place:
   `specs.drawing` (`STA-070`).
6. `theme.file` names a theme: the page has its look and the same content. A theme with too little contrast:
   `check` and `sync --check` exit 1 `repo.theme`, and `spec-page` prints no page (`STA-071`).
7. A bundle made by `new-bundle`: `spec-page` works there with its own rulebook and the neutral theme (`STA-069`,
   `STA-071`).

8. `theme.file` names a theme: the charts and the history page have its look too, and each page names the file and
   its digest (`STA-071`).
9. `git-graph.py` alone in a directory, or with an invalid theme: exit 1 with cause and fix, no page. A `standards.py`
   in the shown repository is never run (`STA-074`).
10. `standards.toml` is not valid TOML, or `theme.file` is a number: `spec-page`, `model-charts`, and `git-graph.py`
   exit 1 `theme.settings` without a page (`STA-071`).
11. A version with a prototype, switches, values, and tasks: the reader operates them, and the page sends nothing. A
    prototype that tries to read the page, to load a file, or to send a request does not succeed, also with
    `--hosted`. A page without such parts has no script (`STA-066`, `STA-068`, `STA-075`).
12. A rulebook without the operated parts: `sync --check` has no finding (`STA-069`).

## A15 A checked release tag

1. `release-tag` for a merged release in both modes, with the network disabled: an annotated tag on the release
   commit, and no other change (`STA-072`).
2. The merged release differs from the approved commit, or `--check` is given: no tag (`STA-072`).
3. A repository with a hook in a folder it tracks: the tag is set, and the hook does not run (`STA-073`).

## A16 A complete review

1. `change-review` on a branch in both modes, with the network disabled: one entry for each changed file, no file
   written (`STA-076`).
2. A filled-in record that lacks one of the files: exit 1, and the file is named (`STA-076`).
3. The change skips a test: the record names it, and a filled-in record without an answer exits 1 (`STA-076`). The
   data lacks a language: `sync --check` exits 1 `lint.safeguards`. A bundle made by `new-bundle`: its checks pass
   (`STA-083`).

## A17 The checks that are due

1. `check-plan` in both modes, with the network disabled: the matrix, and for an occasion its checks; no file written,
   and the entry point does not run (`STA-078`). A branch that switches off a check: with `--base` it is still due
   (`STA-078`).
2. A proof for other files, or without a check that is due: exit 1. `release-tag` for a repository with `[checks]` and a
   release without a proof: no tag (`STA-078`).
3. A weaker core without an exception, or an entry point that is not there: `check` exits 1 `repo.checks`. A preset
   without a value in the data: `sync --check` exits 1 `lint.check-matrix`. A bundle made by `new-bundle`: its checks
   pass (`STA-077`).

## A18 A new project

1. `new-project` for each language, with the network disabled: the files of the template with the new name, and
   `.standards/`; no program but git runs (`STA-079`). Again with the same folder: exit 1, nothing changes.
2. A write fails halfway: what the command created is gone (`STA-079`).
3. A bundle made by `new-bundle`: it holds no project templates, and `new-project` exits 1 there. An installed copy:
   the command does not exist (`STA-003`, `STA-079`).
4. `[libraries]` with an unknown language or topic: `check` exits 1. With a valid library: `check` exits 0, and the
   generated files stay the same (`STA-044`).
5. `check-templates.py` before a release: each template passes, and its planted mistake is found. The unit tests pass
   with the network disabled and without the programs of the languages (`STA-080`).

## A19 Records and their report

1. Without the setting, `sync` writes the same bytes as before. With `adherence.record = true`, the `AGENTS.md`
   block has one more paragraph, and each generated skill is the same. A broken text in the
   bundle is reported by `lint.adherence` (`STA-081`).
2. `adherence` in both modes, with the network disabled: the counts of a known history; no file written; exit 0 also if
   every rule was broken (`STA-082`).
3. A partial clone: nothing is fetched. A history with more commits than the limit: the report says so (`STA-082`).

## Verification

The journeys above are the acceptance tests. Unit tests cover the cases of each message.

| Requirements | Method | Proof |
|---|---|---|
| `STA-001`, `STA-005`, `STA-012`, `STA-013`, `STA-014`, `STA-017`, `STA-021`, `STA-028`, `STA-029`, `STA-040`, `STA-045`, `STA-046`, `STA-047`, `STA-048`, `STA-049`, `STA-051`, `STA-052` | test | unit tests of the command or check |
| `STA-002`, `STA-050`, `STA-053` | test | A7 |
| `STA-003`, `STA-004`, `STA-010`, `STA-016`, `STA-041`, `STA-042`, `STA-044` | test | A2 |
| `STA-006`, `STA-007`, `STA-008`, `STA-009`, `STA-011` | test | A1 |
| `STA-015`, `STA-019`, `STA-020` | test | A3 |
| `STA-018` | test | A3, A6 |
| `STA-022`, `STA-023`, `STA-024`, `STA-025`, `STA-027` | test | A6 |
| `STA-030` | test | A3, A4 |
| `STA-031` | test | A4, A6 |
| `STA-032`, `STA-033`, `STA-034`, `STA-035` | test | A5 |
| `STA-036`, `STA-037`, `STA-038` | test | A4 |
| `STA-039` | test | A4, A7 |
| `STA-043` | test | A1, A2 |
| `STA-054`, `STA-055`, `STA-056` | test | A8 |
| `STA-057` | test | A9 |
| `STA-058` | test | A10 |
| `STA-059`, `STA-060`, `STA-061` | test | A11 |
| `STA-062`, `STA-063`, `STA-064` | test | A12 |
| `STA-065` | test | A13 |
| `STA-066`, `STA-067`, `STA-068`, `STA-069`, `STA-070`, `STA-071`, `STA-074`, `STA-075` | test | A14 |
| `STA-072`, `STA-073` | test | A15 |
| `STA-076`, `STA-083` | test | A16 |
| `STA-077`, `STA-078` | test | A17 |
| `STA-079`, `STA-080` | test | A18 |
| `STA-081`, `STA-082` | test | A19 |
| `STA-026` | inspection | review of the skeletons |
