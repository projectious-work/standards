# standards-release-tag: overview (feature, v2)

Non-normative. Basis: `standards-architecture@v16`. Roadmap items RM-38 and RM-70; ideas
`docs/ideas/2026-12-24-release-tag-command.md` and `docs/ideas/2026-12-27-checks-per-branch.md`.

## Changes from v1

The command also looks for the proof of the checks (`STL-021`), if the project uses the table of
`standards-check-matrix@v1`.

## Goal

A release tag always points to the release that a person approved, and setting it takes one command instead of
several checks by hand.

## Scope and non-goals

In scope: tags of releases and prereleases on `main` and `lts/*`.

- The command does not merge, push, publish, or create a release page.
- It does not run the release gates (`VER-002`). They belong to the release branch, before the approval. It compares
  their proof.
- It does not verify an approval. It records which one the caller names.
- Tags of specifications (`spec/<slug>/v<N>`) are not covered. `check-specs` already compares them with the
  content, but nobody checks them before they are set.

## Success criteria

- The next three releases of the standards are tagged with the command, and no tag has to be corrected.
- The next release of the standards gets its tag with a proof.
- A release that differs from the approved state is found before its tag exists.

## Assumptions and dependencies

- Release commits have the title of `GIT-035`, and `main` and `lts/*` are the lines (`GIT-001`). A bundle for
  another organisation with other names cannot use the command.
- The caller fetched branches, tags, and the head of the release branch before. A host that keeps the heads of pull
  requests (`refs/pull/<n>/head` at GitHub) makes the last one possible after the branch is deleted.

## Decisions and alternatives

- **Set, not push.** The tool stays offline (`STA-002`). In some environments of agents the push of a tag is
  refused; there a person runs the same command in their own clone. This answers the open question of the idea.
- **The command finds the commit.** The title of a release is fixed, so nobody types a commit ID, and a commit that
  is only in the clone is not found. A commit as argument: rejected, it is the mistake the command prevents.
- **The approved commit is required.** It makes the comparison with the approved state possible (`VER-038`). Without
  it the command would only repeat what the title says.
- **The approval stands in the tag.** `VER-040` asks for it in the release record, and the tag travels with the
  repository. A file for it: rejected, it would change the tree after the approval.
- **A final version is compared with its last candidate.** `GIT-044` demands it, and nobody can see it by eye.
- **The proof is copied into the tag.** So it stands beside the approval, also when it came from a file.
- **`--proof` for a forgotten message.** The message of a merged commit cannot be changed, but the files are the same, so
  the proof is worth the same.
- **No option to skip a check.** An exception stays possible: a person sets the tag by hand and records why
  (`VER-042`).

## Risks

| Risk | Level | Response |
|---|---|---|
| The caller names an approval that nobody gave | medium | Tag and output name person and place; the push needs its own right (`GIT-070`) |
| A project keeps its version in a file that the command does not know | low | `--metadata` names it; the finding says so |
| A metadata file changes more than the version, for example a dependency | low | Accepted: the person who approves sees the change in the pull request |
| A proof names checks that never ran | medium | Accepted, as in `standards-check-matrix@v1` |
| The clone is out of date | low | `tag.commit` names the fetch command; the host refuses a push that would move a tag |

## Open points

None.

## Release and rollback

For a project without the table nothing changes, so the release can be a minor one. Without the command, tags are set by hand. A tag that
was set but not pushed can be deleted in the clone (`git tag -d`); a published tag stays (`GIT-039`).

## Trace: architecture requirements to feature requirements

| STA | STL |
|---|---|
| `STA-072` | `STL-001` to `STL-014`, `STL-016` to `STL-018` |
| `STA-078`, `STS-053` (concept) | `STL-021` |
| `STA-073` | `STL-015`, `STL-020` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-051` (concept) | `STL-001` to `STL-020` |
