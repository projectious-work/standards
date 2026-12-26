# standards-change-review: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v14`. Roadmap item RM-62; idea
`docs/ideas/2026-12-26-proven-code-review.md`.

## Goal

Whoever relies on a review can see which files of the change were read, and which were not and why.

## Scope and non-goals

In scope: changes that are committed, compared with the branch they go to.

- The command reviews nothing, starts no agent, and gives no verdict on the change.
- It does not see whether a file was really read, or whether a finding is right.
- It does not replace the security review and its findings list (`SEC-020` to `SEC-024`).
- It does not list the callers of a changed function (`VER-049`); that needs a parser for each language.

## Success criteria

- The next ten reviews of pull requests in this repository use the record. The development note of RM-62 says how
  often the check found a gap. If it never does, the command is questioned again.

## Assumptions and dependencies

- The clone contains the target branch and the history back to the common commit.
- The rules `VER-048` to `VER-052` are part of the bundle.

## Decisions and alternatives

- **The list comes from git, and the check asks git again.** A list that the reviewer writes, or that only the record
  holds, can lack a file without anybody noticing.
- **The record is a TOML file.** People and agents can write it, the tool can read it, and other files of the
  standards have the same form. A Markdown table: rejected, a reason with a line or a bar in it breaks it.
- **Only committed work.** A commit ID identifies exactly what was reviewed. Uncommitted files: rejected, they can
  change after the review.
- **Open findings do not fail the check.** Which severity blocks a merge is a rule of the standards (`SEC-022`,
  `BUD-009`), and a review with findings is a complete review.
- **A renamed file is two entries,** one deleted and one added. Whether git sees a rename depends on a threshold for
  likeness; the list must not depend on it.
- **After a fix, a record for the rest.** The next review can name the last reviewed commit with `--base` and then
  holds only what changed since. Carrying over old states automatically: rejected for now, a fix can make an earlier
  "reviewed" wrong. If the target branch was merged in between, its files are in that list too; then the review
  against the target branch is the better one.
- **A review that skips every file does not pass.** It looked at nothing. A change that only has generated files still
  needs one that somebody read.
- **The record is not committed.** A commit with it would be a new state that the record does not cover.

## Risks

| Risk | Level | Response |
|---|---|---|
| A reviewer marks files as reviewed without reading them | medium | Accepted and stated in the summary. Findings need a concrete case, and a sample can be read again |
| Filling in a long list becomes routine | medium | The success criteria ask whether the check finds gaps |
| Many generated files make the record long | low | Each needs a reason, but a script or an agent can fill in the same reason for all of them |
| Someone names a later commit with `--base`, and the list is too short | medium | Accepted and stated in the summary: the command cannot know the right branch. The output names the branch or commit that was given; a name with two meanings is an error (`STC-002`) |

## Open points

None.

## Release and rollback

The command is new and optional, so the release is minor. Without it, a review follows `VER-048` to `VER-052` by hand.

## Trace: architecture requirements to feature requirements

| STA | STC |
|---|---|
| `STA-076` | `STC-001` to `STC-012`, `STC-014`, `STC-015` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-052` (concept) | `STC-001` to `STC-015` |
