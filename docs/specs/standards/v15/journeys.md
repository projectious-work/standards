# standards: acceptance journeys (concept, v15)

Each journey is observable; the cited requirements make it testable.

## J1 Adopt the bundle in a repository

1. Clone a release tag and run `standards.py install <repo>` (`STS-004`, `STS-016`).
2. Observe `.standards/`, `lock.json`, `s-*` skills with symlinks, and the `AGENTS.md` block;
   text outside the markers is unchanged (`STS-016`, `STS-020`).
3. Add `standards.toml`; `check` exits 0 (`STS-021`).
4. Install from an untagged state: refused without `--allow-unreleased` (`STS-017`).

## J2 Upgrade

1. Rerun `install` from a newer tag (`STS-018`).
2. `lock.json` shows the new version; old `standard-*` skills are gone; `sync --check` exits 0
   (`STS-018`, `STS-019`).
3. Read `CHANGELOG.md` for breaking items before merging (`STS-029`).

## J3 Check a repository

1. Edit a file in `.standards/`: `check` exits 1 and names the file (`STS-021`, `STS-023`).
2. Break a `standards.toml` value: `check` exits 1 naming the key (`STS-021`).
3. Remove `## Security and data` from a spec: `check-specs` exits 1 (`STS-022`).
4. Run with a bad option: exit 2 (`STS-023`).

## J4 An agent works under the standards

1. The agent opens the repository; the always-on block is in `AGENTS.md` (`STS-025`, `STS-015`).
2. A task matches a skill description; the skill loads and names the full standard (`STS-025`).
3. The agent cites a rule by ID in a review; the ID resolves in the bundle (`STS-012`).
4. The tool run by the agent writes nothing outside the repository (`STS-036`, `STS-037`).

## J5 The owner adds a new standard

1. Load `s-standard-design`; follow brief, outline, rules, integrate, verify (`STS-027`).
2. Run `new-standard` with file name, prefix, kind, and title: file, prefix registered, briefing stub (`STS-028`).
3. Write rules with IDs and a briefing of at most six lines (`STS-012`, `STS-014`, `STS-026`).
4. `sync`, then `sync --check` exits 0 (`STS-019`); the new skill exists.

## J6 The owner changes or retires a rule

1. Change the rule text and briefing; keep the ID if the intent is unchanged (`STS-014`).
2. Retire a rule: list it under retired rules with reason; its references still resolve (`STS-012`,
   `STS-014`).
3. A reference to an undefined ID makes `check` exit 1 (`STS-012`).
4. Record the change in `CHANGELOG.md` with the version bump, per the meta-standard (`STS-029`, `STS-014`).

## J7 The owner releases

1. `sync --check`, `check-specs`, and the unit tests pass locally; no CI is involved (`STS-010`,
   `STS-030`).
2. The owner approves the merge (`STS-030`).
3. Choose the version: minor for a rule change, major for a rule products must newly act on
   (`STS-014`).
4. Tag `vX.Y.Z` with a matching `CHANGELOG.md` section, as in J15; the text is public-safe (`STS-029`,
   `STS-031`).

## J8 Bootstrap a bundle for another domain or organisation

1. Run `new-bundle <dir> --name <slug> --owner <text>`: a standalone bundle with `STD` copied as-is (`STS-032`).
2. The skeletons for specification chain, Git, and verification hold structure and marked
   placeholders, no company rule text (`STS-033`).
3. In `<dir>`, the checks exit 0 without edits, listing placeholders as open items; no
   projectious.work branding beyond attribution (`STS-034`).
4. Fill a skeleton with `s-standard-design`; remove one that is still referenced: the check fails
   (`STS-027`, `STS-035`).
5. A repository adopts this bundle instead of the company bundle, never both (`STS-011`).

## J9 Choose a modularization level

1. Leave the level out: `check` behaves as before, and the rules of `minimal` apply (`STS-039`).
2. Set `none` in a repository of scripts: no modularization rule applies (`STS-039`).
3. Set `advanced` without a module map: `check` exits 1 and names the missing file (`STS-040`).
4. Add a correct map: `check` exits 0. Let two modules use each other: `check` exits 1 (`STS-040`).

## J10 Keep feature flags short-lived

1. Keep no `flags.toml`: `check` says nothing about flags (`STS-041`).
2. List a release flag without its removal date: `check` exits 1 and names the flag (`STS-041`).
3. Let the removal date of a flag pass: `check` and the release check warn with the flag, its owner,
   and the days overdue, and exit 0 (`STS-041`).
4. Remove the flag, its old code, and its entry: the warning is gone (`STS-041`).
5. Read in the architecture standard which state a flag has when its value is missing (`STS-042`).

## J11 Choose models per task

1. Keep no `models.toml`: `check` says nothing about models (`STS-044`).
2. Ask an agent to set up and refresh the choice, with one own model and one excluded provider: a pull
   request proposes a model per task type, each value with source and date; the own model is considered,
   the excluded provider is absent (`STS-043`, `STS-044`).
3. Open the charts: the efficient models, the models in use, and their tasks are visible (`STS-045`).
4. Recommend a model the project cannot use: `check` exits 1 (`STS-043`, `STS-044`).
5. Wait past the limit: `check` warns and exits 0 (`STS-044`).

## J12 Tune a value of the rules

1. Set nothing: `check` and the agent views stay as they were, and `config` lists the defaults
   (`STS-046`, `STS-047`).
2. Lower the limit of parallel sub-agents: `config` prints the new number and names `standards.toml`;
   after `sync` the `AGENTS.md` block names it too (`STS-046`, `STS-047`).
3. Extend the deadline for critical vulnerabilities: `check` exits 1 and the default stays in force. Add
   an approved exception: `check` exits 0 and the longer deadline applies (`STS-046`).

## J13 Change a rule with its consequences in view

1. An owner plans to change a rule: `impact` lists the rules, skills, specifications, and files that
   depend on it (`STS-048`).
2. A consumer maintainer runs the same command in a repository that uses the standards and also sees the
   places in their own files (`STS-048`).

## J14 Approve a contract

1. An agent asks for approval of new specification versions: the owner gets one page that starts with what
   the contracts are about, what changes, and what is to be approved (`STS-049`, `STS-050`).
2. The owner sees the most important screens and diagrams in the summary and the changed requirements
   below (`STS-049`, `STS-050`).
3. A draft without a summary or a required diagram: `check-specs` exits 1 (`STS-049`).

## J15 Tag a release

1. The release is approved and merged. An agent runs `release-tag` with the version, the approved commit, the
   approver, and the place of the approval: the tag is set in the clone, and the output names the command that
   publishes it (`STS-051`).
2. The merged release differs from the approved commit, or its changelog entry is missing: exit 1, no tag
   (`STS-051`).
3. The agent may not publish tags: a person runs the same command in their own clone (`STS-051`).

## J16 Review a change

1. An agent reviews a pull request: the tool gives it the list of changed files, and the check of the filled-in record
   passes; the record names the files that were left out and why (`STS-052`).
2. The agent left out a file without saying so: the check exits 1 and names it (`STS-052`).
3. The change skips a test, in any language with a guide: the record names the test, and its check exits 1 until there
   is an answer (`STS-052`).

## J17 Run the checks that fit the step

1. An agent wants to merge a fix into an older line: `check-plan` names the checks that are due. The entry point of the
   repository runs them and prints a proof, which the tool accepts (`STS-053`).
2. The proof lacks a check, or the files changed since: exit 1 with the cause (`STS-053`).
3. A project sets another value for a check outside the core: the plan shows it. For a check of the core, `check`
   exits 1 until there is an exception (`STS-053`).
4. A release is merged without a proof: `release-tag` sets no tag. In a repository that does not use the table, it works
   as before (`STS-053`).
5. A change switches off a check outside the core: with the name of the target branch, the check is still due, and the
   tool names it. The next change no longer needs it (`STS-053`).

## J18 Start a project

1. A user starts a project in one of the eight languages: the folder holds a working example and the standards. After
   the packages are installed, its checks pass (`STS-054`).
2. The folder holds anything but `.git` and `LICENSE`: exit 1, nothing changes (`STS-054`).
3. The trial before a release finds a template whose tools no longer fit together: it is updated before the release
   (`STS-054`).
4. A project names another library for a topic in its settings: agents use it, and `check` exits 0. An unknown topic:
   `check` exits 1 with the key (`STS-055`).

## J19 See whether the standards arrive

1. A project switches the records on: agents are asked for the lines. After some merges, `adherence` prints how often
   each skill was used or missed, which rules were found broken, and how many changes have no lines (`STS-056`).
2. A project does not switch it on: its generated files stay the same. Without lines in the history, `adherence`
   prints the number of changes, skipped checks, and exceptions (`STS-056`).
3. A learning run finds a skill that was missed several times and did harm: it proposes a better description, and a
   person decides (`STS-056`).

## Verification

The journeys above are the acceptance tests. Unit tests cover the cases of each message.

| Requirements | Method | Proof |
|---|---|---|
| `STS-001`, `STS-002`, `STS-003`, `STS-005`, `STS-006`, `STS-007`, `STS-008`, `STS-009`, `STS-013`, `STS-024`, `STS-038` | inspection | review of the text and the release |
| `STS-004`, `STS-016`, `STS-017`, `STS-020` | test | J1 |
| `STS-010`, `STS-030`, `STS-031` | test | J7 |
| `STS-011`, `STS-032`, `STS-033`, `STS-034`, `STS-035` | test | J8 |
| `STS-012` | test | J4, J5, J6 |
| `STS-014` | test | J5, J6, J7 |
| `STS-015`, `STS-025`, `STS-036`, `STS-037` | test | J4 |
| `STS-018` | test | J2 |
| `STS-019` | test | J2, J5 |
| `STS-021` | test | J1, J3 |
| `STS-022`, `STS-023` | test | J3 |
| `STS-026`, `STS-028` | test | J5 |
| `STS-027` | test | J5, J8 |
| `STS-029` | test | J2, J6, J7 |
| `STS-039`, `STS-040` | test | J9 |
| `STS-041`, `STS-042` | test | J10 |
| `STS-043`, `STS-044`, `STS-045` | test | J11 |
| `STS-046`, `STS-047` | test | J12 |
| `STS-048` | test | J13 |
| `STS-049`, `STS-050` | test | J14 |
| `STS-051` | test | J15 |
| `STS-052` | test | J16 |
| `STS-053` | test | J17 |
| `STS-054` | test | J18 |
| `STS-056` | test, inspection | J19; review of the rules on records |
| `STS-055` | test, inspection | J18; review of the tables in the guides |
