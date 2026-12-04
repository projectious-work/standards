# Handover: standards v3.0.0 release

Paused 2026-12-04 per `AUS-022` to `AUS-024` (`s-pause`). Remove this file
before the branch is merged (`AUS-021`).

## 1. Goal and scope

Release v3.0.0 of the company standards from the owner's improvement notes
(`tmp/standards improvements.txt`, untracked). Owner decisions are recorded in
the standards and in `CHANGELOG.md` `[Unreleased]` (no processkit records: its
MCP server never connected).

## 2. Branch and commit

- Branch `chore/standards-v3`, from `main` (`cacce47`, v2.3.0); 24 commits
  ahead incl. this pause commit; previous tip `535ca9e`.
- **Not pushed**: the container has no GitHub credentials (no git credential
  helper, `gh` not logged in).
- Merged helper branches `chore/v3-*` exist locally only; delete after merge.

## 3. Done, with checks

- All content of v3.0.0 per `CHANGELOG.md` `[Unreleased]`: rule IDs,
  `standards.toml`, working agreement, security split, operations, language
  guides (11, with library lists), ISO 27001 mapping, spec kinds and
  `docs/specs/`, approval modes, git-graph tool, models-and-cost rules
  (`BUD-015`–`BUD-020`), `s-` skill prefix (`ABL-042`), pause/resume
  (`AUS-021`–`AUS-027`), self-sufficiency (standards/README.md).
- Two independent review rounds (text and scripts); all blocker and major
  findings fixed. Changes after round 2 (softenings, cost rules, `s-` rename,
  pause/resume, libraries) were verified by checks and tests only.
- Checks at `535ca9e`: `python3 scripts/standards.py sync --check` exit 0;
  `check-specs` and `check-specs --base main` ok;
  `python3 -m unittest discover -s scripts/tests` 101 tests OK.

## 4. In progress

Nothing uncommitted except the owner's local `.gitignore` edit (aibox lines,
incl. `.agents/skills/`, which hides new generated skills; force-add them).
Untracked aibox/processkit files are not part of this work.

## 5. Decisions

Taken by the owner: all proposal decisions (spec kinds, `docs/specs/`, keep
`lts/`, Chicago TDD, approval modes, configurable writing language default
English, extra languages Zig/C/Terraform/Ansible, keep git-graph), the three
softenings (AIA-007/018/038, ABL-001/003/010/038), cost rules in v3.0.0,
`s-` prefix and self-sufficiency, library gaps, and "push and PR, merge and
release directly" (approval for the current revision of this branch).

Open for a person: none blocking. Optional: browser check of the git-graph
page (`python3 scripts/git-graph.py -o git-graph.html`).

## 6. Next actions

1. Owner signs in: `! gh auth login` (HTTPS, web browser), then
   `! gh auth setup-git`.
2. Remove this handover in a commit, rerun the checks of section 3.
3. `git push -u origin chore/standards-v3`; open the PR to `main` with the
   body in section 8; squash-merge with title
   `feat!: standards v3.0.0 (#<pr>)`; record the conversational approval.
4. Create `release/v3.0.0` from `main`: one commit
   `chore(release): v3.0.0` turning `[Unreleased]` into
   `[3.0.0] - <date>`; run release gates; squash-merge.
5. Annotated tag `v3.0.0` on the squash commit; push the tag; GitHub release
   from the changelog section; delete merged branches.

## 7. Risks and unverified claims

- git-graph page behavior not verified in a real browser.
- `standards.py` lacks type hints and docstrings (`LNG-PY-013`); deferred.
- Repository settings may require a GitHub review for merges to `main`
  (`GIT-064`); if so, report the mismatch instead of bypassing it.

## 8. PR body

See section 3 for verification; summary: `CHANGELOG.md` `[Unreleased]`.
Approval: owner approved push, merge, and release in the working
conversation on 2026-12-04.
