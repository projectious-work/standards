# standards-check-matrix: overview (feature, v2)

Non-normative. Basis: `standards-architecture@v19`. Roadmap item RM-79.

## Changes from v1

A trial on 2026-12-30 set `lint` and `standards` to `never` in a branch of this repository, and `check-plan` accepted a
proof without them. With `--base`, the target branch now decides as well. The owner chose this on 2026-12-30.

## Goal

Every push, merge, and release runs the checks that fit it, without anybody having to remember them. A project can
change the choice, make it simpler, or skip a check once, and everybody can see that it did.

## Scope and non-goals

In scope: the default matrix, the setting, the proof, the rules for the entry point and the hook. The first user is the
standards repository itself, with its own entry point and hook.

- The tool runs no check. It says which ones are due and compares the result.
- No CI service and no GitHub Actions (`VER-002`).
- The checks themselves come from other places: the language guides, the project's own checks (`VER-055`), and later
  the project templates (RM-69) and profiling (RM-68).
- No checks of a project's own in the matrix. They run as part of `standards`, `risk`, or `tests`.
- No rules by file or folder. The entry point decides whether a change touches the subject of a check.

## Success criteria

- The next ten merges into this repository carry a proof that `check-plan` accepted.
- `push` takes less than one minute here. A slow one gets bypassed.
- The first release after this one gets its tag with a proof.

## Assumptions and dependencies

- The project has an entry point. An agent builds it once from the rules and the language guides.
- The message of a squash commit can be set when it is merged. At GitHub, Gitea, and GitLab this holds.
- `standards-release-tag@v2` uses the proof.

## Decisions and alternatives

- **The occasion decides, not only the target branch.** A fix and a release both go into `lts/v1`, but need different
  checks. A matrix by target branch alone: rejected.
- **A small core stays mandatory.** Decided by the owner on 2026-12-28. Everything else is free. A project that may
  switch off everything: rejected.
- **The tool names and compares, the project runs.** The tool never runs content of a repository (`STA-053`). A runner
  in `standards.py`: rejected for that reason, and it would need to know every language.
- **The proof stands in the message of the merge commit.** It travels with the history, reaches every clone, and
  changes no file, so it can name the exact state. A file in the repository: rejected, adding it changes the state
  that it describes. Git notes: rejected, they are not fetched by default, and some environments may not push them.
- **The proof names the tree, not the commit.** A squash merge makes a new commit with the same files.
- **Plain lines, not TOML or JSON.** They fit into a commit message, and a shell script can write them.
- **Measurement is a check, profiling is not.** A gate needs a limit. The search for the cause follows a failed
  measurement (RM-68).
- **No result `failed`, and no proof for a push.** The entry point stops at a failure, and nobody compares a proof of a
  push.
- **Three values for a cell.** A free condition for each cell: rejected, it would be a small language of its own.

- **The stronger value applies, the change itself is not refused.** A project may weaken its matrix, but the change
  that does so passes the old one first. A finding for each weaker value: rejected, a reviewed change of the settings
  would then need an exception.
- **An option, not the default.** The tool cannot know the target branch, and present entry points go on working.
- **A broken target does not stop the change.** An error: rejected, then nobody could merge the repair. The branch
  cannot break its target, so nobody gains by it.
- **The target as it is now, not the common commit.** If the target got stronger meanwhile, the change has to pass
  that as well after the merge.

## Risks

| Risk | Level | Response |
|---|---|---|
| Someone writes a proof without running the checks | medium | Accepted and stated in the summary. A project can require the result at its git host |
| `not-applicable` is used too generously | medium | The condition stands in the entry point, which is reviewed like code; the reason stands in the history |
| The target branch moves often, and checks run twice | medium | Small changes and the preset `light`; the second run is only needed if the files differ |
| A slow `push` check is bypassed | medium | The success criteria limit it; `merge` runs the rest anyway |
| A project sets a cell to `never` for good, and nobody notices | low | The first line of `check-plan` counts the changed values; the setting is reviewed |
| An entry point does not pass `--base` | medium | The merge check asks with it (`STP-019`) and refuses the proof; the templates and this repository are changed with the release |
| A change makes the entry point check less | medium | Accepted here and stated in the summary; `change-review` names the entry point as a place |
| A first table is weaker than the default | low | Accepted and stated in the summary: a project without a table never had to pass one |
| A change edits `checks.toml` of the standards, and no comparison sees it | low | In a project, `check` finds an edited file of the standards; in the standards repository, the file is reviewed |
| Someone writes the squash message without the proof | low | `release-tag` also accepts the proof as a file |

## Notes for the implementation

- A release tag for an older line is set with the bundle of that line, from a checkout of it. A newer bundle may know
  checks that the proof never had.
- The exception to `VER-066` is one for the whole core, because an exception names a rule (`PRF-005`). Its reason says
  which check is meant.

## Open points

None.

## Release and rollback

The option is new and optional, so the release can be a minor one. A project adds `--base` to its entry point when it
installs the release. To go back, it removes the option before it installs the previous release.

## Trace: architecture requirements to feature requirements

| Source | STP |
|---|---|
| `STA-006` | `STP-001`, `STP-002` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-053` | `STP-006`, `STP-008` |
| `STA-077` | `STP-001` to `STP-006` |
| `STA-078` | `STP-007` to `STP-016`, `STP-025` to `STP-028` |
| `STS-053` (concept) | `STP-001` to `STP-028` |
