# standards-check-matrix: requirements (feature, v1)

Normative, *EARS* style. IDs `STP-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v16`
(`STA-NNN`). Terms of the basis apply. Additional terms: **occasion** = one of `occasion.*`; **check** = one of
`check.*`; **cell** = the value of a check at an occasion, `always`, `changed`, or `never`; **matrix** = all cells;
**core** = the cells that `core` in the catalog names; **project table** = `[checks]` in `standards.toml`; **entry
point** = the file that `checks.runner` names; **proof** = lines of the format `proof`; **today** = the local date of
the machine. `interfaces.toml` holds the occasions, checks, defaults, formats, output, and messages; this file cites
their `id`s.

## Default matrix

- **STP-001** The bundle SHALL hold the occasions, the checks, both presets, and the core as data (format
  `check-matrix`), with the values of the catalog. `standards.py` SHALL hold none of them (`STA-006`).
- **STP-002** The bundle lint SHALL report `lint.check-matrix` if this data breaks its form, names a check or an
  occasion that the settings schema does not know or lacks one it knows, has a preset without a value for a cell, names
  a rule that is not defined, or has a core cell that is not `always` in every preset. A bundle without the data SHALL
  get no finding about it.

## Matrix in force

- **STP-003** The value of a cell in force SHALL be the one in the project table, if there is one and `STP-005` does
  not reject it; else that of the preset that `checks.preset` names; else that of the preset `standard`.
- **STP-004** The settings schema SHALL accept the project table with the keys of `settings`. `checks.runner` SHALL be
  required in it.
- **STP-005** If the project table gives a core cell another value than `always`, and `repository.exceptions` has no
  entry for `VER-066` whose `expires` is today or later, then the value SHALL NOT apply, and `check` and `sync --check`
  SHALL report `checks.core`. Every other cell SHALL need no exception.
- **STP-006** `check` and `sync --check` SHALL report `checks.runner` if the entry point is not a regular file inside
  the repository. The tool SHALL NOT run it.

## Command

- **STP-007** `check-plan` SHALL print the matrix in force (`output.matrix`). `check-plan <occasion>` SHALL print each
  check with a cell other than `never`, in the order of the catalog, with the value of the cell (`output.plan`). Both
  SHALL work in both modes and also without a project table.
- **STP-008** `check-plan <occasion> --proof <file>` SHALL check the proof in the file against the commit `HEAD`.
  `check-plan <occasion> --commit <ref>` SHALL check the proof in the message of that commit against that commit. The
  matrix SHALL be that of the `standards.toml` in the commit.
- **STP-009** An unknown occasion, two occasions, an unknown or repeated option, both options together, or one of them
  without an occasion SHALL be a usage error (exit 2).
- **STP-010** If the bundle has no matrix, `standards.toml` cannot be read or breaks its schema, or the ref names no
  commit, the command SHALL report `plan.none`, the errors of the settings, or `plan.commit`, and print no plan.

## Proof

- **STP-011** The proof SHALL be found by its lines: exactly one that begins with `Checks: `, and those that begin with
  `Check: `. All other lines SHALL be ignored. No such line, two lines `Checks: `, a line that breaks the format, or a
  file of more than 1,000,000 bytes SHALL be `proof.none`, `proof.twice`, `proof.line`, or `proof.size`.
- **STP-012** If the occasion or the tree of the proof is not that of the call, the command SHALL report
  `proof.occasion` or `proof.tree`. The comparison SHALL use the tree, so that a proof stays valid when a squash merge
  leaves the files unchanged.
- **STP-013** Each check with the cell `always` or `changed` SHALL have exactly one line. Accepted SHALL be:
  - `passed` with a number of items of at least 1, or with 0 and a reason (`VER-045`);
  - `not-applicable` with a reason, only for the cell `changed`; and
  - `skipped` with a reason and the name of the person who decided it, except for a core cell of `release` and
    `release-lts`.

  Everything else, `failed` included, SHALL be `proof.check`. A line for a check with the cell `never` SHALL be
  accepted if its form is right; one for an unknown check SHALL be `proof.check`.
- **STP-014** All problems SHALL be reported in one run. If there are none, the command SHALL print `output.accepted`,
  with each skipped check, its reason, and the name, and exit 0; otherwise it SHALL exit 1.
- **STP-015** The command SHALL write no file and contact no server. The same commit, proof, bundle, and day SHALL
  give the same output.

## Release tag

- **STP-016** The module that checks proofs SHALL offer this check to the module `releases`. The command `release-tag`
  uses it as `standards-release-tag@v2` defines.

## Rules in the standards

- **STP-017** The verification standard SHALL define the occasions (`VER-063`), the matrix and that `VER-017`,
  `VER-018`, and `VER-020` ask only for the checks in force where a repository has the project table (`VER-064`), the
  setting (`VER-065`), and the core (`VER-066`). It SHALL show the default matrix as a table that is equal to the data.
- **STP-018** It SHALL define the entry point (`VER-067`):
  1. It is called as `<runner> <occasion>`, asks `check-plan` for the checks, and holds no copy of the matrix.
  2. It ends at the first failure with an exit status other than 0, and prints no proof then.
  3. It fails if a check selected nothing and there is no reason (`VER-045`).
  4. For every occasion except `push`, it refuses to start while files of the repository have uncommitted changes,
     because a proof names a commit.
  5. After success it prints the proof on standard output and everything else on standard error.
  6. It reports a check as `not-applicable` only by a condition that is written in it, never by the judgment of the
     agent that calls it.
- **STP-019** It SHALL define the proof (`VER-068`): it goes into the pull request and into the message of the squash
  commit; an agent merges only after `check-plan` accepted it; and if the target branch moved, so that the merged
  files differ, the checks of the occasion run again on the merged commit (`GIT-025`).
- **STP-020** It SHALL define how a check is skipped once (`VER-069`): only a person decides it (`GIT-075`), with a
  reason, and the proof shows it. At a release, no check of the core can be skipped.
- **STP-021** It SHALL recommend a `pre-push` hook that calls the entry point with `push` (`VER-070`), and say that each
  clone activates it once and that it can be bypassed. It SHALL allow a project to report the result to the git host
  and to require it there before a merge (`VER-071`); that is not CI (`VER-002`).
- **STP-022** Setting up the project table SHALL be a recommendation. A repository without it SHALL keep its present
  rules, and get the same result from `check` as before.

## Quality

- **STP-023** Performance efficiency: each call SHALL finish within 1 second in a repository of 20,000 files on a
  computer that is at most five years old.
- Usability: each finding names the cell, the line, or the check, and the fix (`STA-046`).

## Security and data

- **Surfaces and trust boundaries:** arguments, `standards.toml`, the proof, and commit messages. All of them are
  untrusted: they are parsed and compared, never run. The ref goes to git after `--end-of-options` (`STA-053`).
- **STP-024** The command SHALL print text of the proof and of arguments on one line and without control characters.
- **STRIDE:** spoofing: whoever writes a proof can claim checks that never ran, or name a person who decided nothing;
  the tool cannot see it, and the summary says so. A project that needs more requires the result at its git host
  (`STP-021`). Tampering: a proof of other files is refused (`STP-012`); a weaker core needs a reviewed exception
  (`STP-005`). Repudiation: the merge commit holds the proof and the name behind each skipped check. Information
  disclosure: reasons and names become as public as the history; the standard says so. Denial of service: limit for
  the size of a proof (`STP-011`), time limit for git (`STA-052`). Elevation of privilege: the tool never runs the
  entry point (`STP-006`). A hook runs only after a person activated it in their clone.
- **Data:** names of people who decided to skip a check, in commit messages. Class: that of the repository. They are
  kept as long as the history, so a role may stand in place of a name.
- **Secrets, authentication, authorization, cryptography:** none.
