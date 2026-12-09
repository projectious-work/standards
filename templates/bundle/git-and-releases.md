# Git and releases

## Purpose and scope

This standard defines branches, commits, merges, and releases for the repositories of the bundle.

## Cycle

- **GIT-001** A branch name states its purpose: {{decide: branch name pattern}}.
- **GIT-002** A commit message states what changed and why: {{decide: commit message format}}.

## Roles and approvals

- **GIT-003** A change reaches the main branch only after {{decide: who approves a merge}} approved it.

## Evidence

- **GIT-004** A release is a tag of the form {{decide: release tag pattern}} on a commit that passed the release gate of `VER-001`.
- **GIT-005** A release records its gate results in {{decide: where release evidence is kept}}.

## Agent briefing

> Name branches and write commits as the rules say.
> Merge only after approval; tag releases only after the gate passed.
> Keep release evidence with the release.
