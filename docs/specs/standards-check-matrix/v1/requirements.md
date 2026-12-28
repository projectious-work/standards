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
  SHALL report `checks.core`. One such exception opens every core cell. Every other cell SHALL need no exception.
  With an exception, the cell follows the rules of its value, no longer those of the core.
- **STP-006** `check` and `sync --check` SHALL report `checks.runner` if the entry point is not a regular file inside
  the repository, and `checks.data` if there is a project table but the bundle has no matrix. The tool SHALL NOT run the
  entry point.

## Command

- **STP-007** `check-plan` SHALL print the matrix in force (`output.matrix`). `check-plan <occasion>` SHALL print each
  check with a cell other than `never`, in the order of the catalog, with the value of the cell (`output.plan`). Both
  SHALL work in both modes and also without a project table. They use `standards.toml` of the work tree and need no git.
- **STP-008** `check-plan <occasion> --proof <file>` SHALL check the proof in the file against the commit `HEAD`.
  `check-plan <occasion> --commit <ref>` SHALL check the proof in the message of that commit against that commit. The
  project table and the exceptions SHALL be those of `standards.toml` in this commit; without that file, there is no
  project table. The data and the schema SHALL always be those of the bundle that the command belongs to.
- **STP-009** An unknown occasion, two occasions, an unknown or repeated option, both options together, or one of them
  without an occasion SHALL be a usage error (exit 2).
- **STP-010** If the bundle has no matrix, `standards.toml` cannot be read or breaks its schema, or the ref names no
  commit (`HEAD` included, also outside a git repository), the command SHALL report `plan.none`, the errors of the
  settings, or `plan.commit`, and print no plan.

## Proof

- **STP-011** The text that holds the proof SHALL be UTF-8 and at most 1,000,000 bytes, as a file and as a commit
  message; otherwise, `proof.text` is the only finding. Only a line feed SHALL end a line; a carriage return before it is
  ignored. The proof SHALL be the one line that begins with `Checks: ` and all lines that begin with `Check: `; other lines
  are ignored. No line `Checks: ` SHALL be `proof.none`, more than one SHALL be `proof.twice`, and each of them is
  then the only finding. A line of the proof that breaks the format, or names an unknown occasion or check, SHALL be
  `proof.line`.
- **STP-012** If the occasion of the proof is not that of the call, `proof.occasion` SHALL be the only finding besides
  those of `proof.line`. If the tree is not that of the commit, the command SHALL report `proof.tree`. The comparison
  SHALL use the tree, so that a proof stays valid when a squash merge leaves the files unchanged.
- **STP-013** Each check with the cell `always` or `changed` SHALL have exactly one line, and a check with the cell
  `never` at most one. Accepted SHALL be:
  - `passed` with at least 1 item;
  - `passed 0` with a reason (`VER-045`), for a core cell only if the check has `may_be_empty`;
  - `not-applicable` with a reason, but not for the cell `always`; and
  - `skipped` with a reason and the name of the person who decided it, but not for a core cell of `release` or
    `release-lts`, and never for a check whose cells are all core (`secrets`), unless an exception changed the cell.

  Everything else SHALL be `proof.check`. A check whose line is a finding of `proof.line` SHALL get no second finding,
  if the word directly after `Check: ` is this check.
- **STP-014** The findings SHALL come in one run in this order: `proof.line` in the order of the lines, `proof.occasion`,
  `proof.tree`, `proof.check` in the order of the catalog, one for each check. If the line `Checks: ` is a finding of
  `proof.line`, the comparisons of `STP-012` are left out; the checks are still compared for the occasion of the call. Without a finding, the command SHALL print `output.accepted` and exit 0;
  otherwise it SHALL exit 1.
- **STP-015** The command SHALL write no file and contact no server. The same commit, proof, bundle, and day SHALL
  give the same output.

## Release tag

- **STP-016** The module that checks proofs SHALL offer this check to the module `releases`. The command `release-tag`
  uses it as `standards-release-tag@v2` defines.

## Rules in the standards

- **STP-017** The verification standard SHALL define the occasions (`VER-063`), the matrix (`VER-064`), the setting
  (`VER-065`), and the core (`VER-066`). `VER-064` SHALL show the default matrix as a table that is equal to the data,
  and assign each duty of `VER-017`, `VER-018`, and `VER-020` to one check. Where a repository has the project table,
  these three rules ask only for the checks in force. A duty without a check SHALL remain.
- **STP-018** It SHALL define the entry point (`VER-067`):
  1. It is called as `<runner> <occasion>`, asks `check-plan` for the checks, and holds no copy of the matrix. Each
     `--skip <check> <name> <reason>` leaves out one check (`STP-020`).
  2. It ends at the first failure with an exit status other than 0, and prints no proof then.
  3. It fails if a check selected nothing and there is no reason (`VER-045`).
  4. For every occasion except `push`, it refuses to start while the work tree differs from the commit, untracked files
     that are not ignored included, because a proof names a commit.
  5. After success it prints the proof on standard output and everything else on standard error. For `push` it prints
     no proof.
  6. It reports a check as `not-applicable` only by a condition that is written in it, never by the judgment of the
     agent that calls it.
- **STP-019** It SHALL define the proof (`VER-068`): it goes into the pull request and into the message of the squash
  commit, and an agent merges only after `check-plan` accepted it. If the target branch moved, so that the merged
  files differ, the checks of the occasion run again on the merged commit (`GIT-025`), and the new proof goes into a
  comment of the pull request.
- **STP-020** It SHALL define how a check is skipped once (`VER-069`): only a person decides it, with a reason. The line
  in the proof is then the record that `GIT-075` asks for, and it holds for this one merge or release. `GIT-075` SHALL say
  so. What cannot be skipped stands in `STP-013`.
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
- **STP-024** The command SHALL print text of the proof and of arguments on one line, with control characters escaped.
- **STRIDE:** spoofing: whoever writes a proof can claim checks that never ran, or name a person who decided nothing;
  the tool cannot see it, and the summary says so. A project that needs more requires the result at its git host
  (`STP-021`). Tampering: a proof of other files is refused (`STP-012`); a weaker core needs a reviewed exception
  (`STP-005`). Removing the project table removes the core and the proof; it is a reviewed change of a file.
  Repudiation: the merge commit holds the proof and the name behind each skipped check. Information
  disclosure: reasons and names become as public as the history; the standard says so. Denial of service: limit for
  the size of a proof (`STP-011`), time limit for git (`STA-052`). Elevation of privilege: the tool never runs the
  entry point (`STP-006`). A hook runs only after a person activated it in their clone.
- **Data:** names of people who decided to skip a check, in commit messages. Class: that of the repository. They are
  kept as long as the history, so a role may stand in place of a name.
- **Secrets, authentication, authorization, cryptography:** none.
