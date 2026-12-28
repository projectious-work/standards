# standards-release-tag: acceptance journeys (feature, v2)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`.

## L1 Tag a merged release

1. Squash-merge a release branch and run the command with the approved head of the branch: an annotated tag on
   the release commit, with the message `tag-message`, and the push command as the last line (`STL-001`,
   `STL-004`, `STL-015`, `STL-017`).
2. A later commit is on `main`: the tag still points to the release commit (`STL-004`).
3. `--check`: the same checks, no tag (`STL-003`).
4. `git status` and every other tag are unchanged, and the network was never used (`STL-016`).
5. The same in a consumer repository (`STL-001`).

## L2 Something is wrong

1. A commit was added to the release branch after the merge, so that it differs: `approved tree` fails and names
   the file (`STL-008`).
2. The release commit itself given as approved: `tag.approved-self`. An unknown ref: `tag.approved` (`STL-005`).
3. The release was merged in the clone but not at the remote: `tag.commit` (`STL-004`).
4. The changelog has no section, no date, no content, or a newer version above: `changelog` fails (`STL-010`).
5. Two mistakes at once: both appear in one run, and no tag is set (`STL-018`).
6. The tag exists: `tag.exists`, and it does not move (`STL-005`).
7. A merge commit instead of a squash commit: `squash commit` fails (`STL-006`). Two lines with different commits
   of the same version: `tag.twice` (`STL-004`).

## L3 Version and content

1. A version below one that is already released: `version order` fails (`STL-009`).
2. `pyproject.toml` states the old version: `version metadata` fails; a private npm package does not matter
   (`STL-011`).
3. The release commit changes code: `release content` fails. It changes a file `VERSION`: it fails until
   `--metadata VERSION` names the file (`STL-012`).

## L4 Candidate, long-term support, second person

1. Tag `-rc.1` and `-rc.2`, then the final version with only a changelog entry added: all pass. With a code change
   after the last candidate: `release candidate` fails (`STL-013`).
2. The last candidate has no tag in the clone: a finding (`STL-013`).
3. `v1.0.1` on `lts/v1` while `main` is at `v2.0.0`: passes. `v3.0.0` on `lts/v1`: `version line` fails
   (`STL-007`).
4. Mode `second-person` and an approver who is not listed: `approver` fails (`STL-014`).

## L5 Safety and misuse

1. A tracked folder as `core.hooksPath` with a hook: the tag is set, the hook does not run (`STL-020`).
2. `--sign` with a key that does not work: `git.tag`, no tag (`STL-015`).
3. `1.4.0`, `v1.4`, `v1.4.0-rc.0`, `v1.4.0-test`, a missing option, `--approver` with a line break: exit 2
   (`STL-002`).

## L6 Proof of the checks

1. No project table: `checks` does not apply, and the tag is set as before, also with `--proof` (`STL-021`).
2. With the project table and a complete proof in the message of the release commit: `ok`, and the message of the tag ends
   with the lines of the proof (`STL-015`, `STL-021`).
3. No proof in the message: `checks` fails. With `--proof <file>` and the proof of the approved commit: `ok`, because both
   have the same tree (`STL-021`).
4. A proof for `merge`, for another tree, without `tests`, or with `tests skipped by Dana: no time`: `checks` fails, no tag
   (`STL-021`). On `lts/v1` the occasion is `release-lts` (`STL-021`).
5. The message holds a wrong proof and `--proof` names a right one: `ok`; the other way round: it fails (`STL-021`).
6. `[checks.release] docs = "sometimes"` in the release commit: or an exception with `expires = "soon"`: `checks`
   fails with this error only (`STL-021`).

## Verification

The journeys above are the acceptance tests, in `scripts/tests/test_release_tag.py`.

| Requirements | Method | Proof |
|---|---|---|
| `STL-001`, `STL-003`, `STL-015`, `STL-016`, `STL-017` | test | L1 |
| `STL-004`, `STL-005`, `STL-006`, `STL-008`, `STL-010`, `STL-018` | test | L2 |
| `STL-009`, `STL-011`, `STL-012` | test | L3 |
| `STL-007`, `STL-013`, `STL-014` | test | L4 |
| `STL-002`, `STL-020` | test | L5 |
| `STL-021` | test | L6 |
| `STL-019` | inspection | review of the Git standard |
