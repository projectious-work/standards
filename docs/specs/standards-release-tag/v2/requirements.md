# standards-release-tag: requirements (feature, v2)

Normative, *EARS* style. IDs `STL-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v16` (`STA-NNN`). Terms of the basis apply. Additional terms: **version** = the
argument, a release `vX.Y.Z` or a prerelease; **line** = `main` or a branch `lts/*`; **release commit** = the
commit that the tag will point to (`STL-004`); **approved commit** = the head of the release branch that a
person approved; **metadata file** = a file of `metadata` in `interfaces.toml` or named with `--metadata`;
**proof** and **project table** = as in `standards-check-matrix@v1`.
`interfaces.toml` holds the output, the checks, and the messages; this file cites their `id`s.

## Command

- **STL-001** `release-tag <version>` SHALL need `--approved`, `--approver`, and `--channel`, and SHALL accept
  `--metadata` (repeatable), `--proof`, `--sign`, and `--check`. It SHALL work in both modes.
- **STL-002** The version SHALL have the form `vX.Y.Z` or `vX.Y.Z-<stage>.<N>`, with a stage of `alpha`, `beta`,
  `rc` and `N` from 1 (`GIT-041`, `GIT-042`). Another form, a missing or repeated option, an unknown option, or a
  value of `--approved`, `--approver`, or `--channel` that is not one line of 1 to 200 printable characters SHALL
  be a usage error (exit 2).
- **STL-003** With `--check` the command SHALL run every check and set no tag.

## Which commit gets the tag

- **STL-004** The release commit SHALL be the newest commit in the first-parent history of a line whose title is
  `chore(release): <version>`, alone or followed by ` (#<number>)`. Lines SHALL be the branches of the remote
  `origin` as the clone knows them; if the clone has none of them, the local branches. A commit on
  several lines SHALL count once, for `main` first. No line, no such commit, or two different ones SHALL be
  reported as `tag.lines`, `tag.commit`, or `tag.twice`.
- **STL-005** If a tag with the name of the version exists, the command SHALL report `tag.exists`, whatever
  it points to. If `--approved` names no commit of the clone, it SHALL report `tag.approved`; if it names the
  release commit itself, `tag.approved-self`, because that comparison would prove nothing.

## Checks

- **STL-006** `squash commit`: the release commit SHALL have at most one parent (`GIT-069`).
- **STL-007** `version line`: on `lts/vN` or `lts/vN.M` the version SHALL have that major, and minor, version
  (`GIT-046`). On `main` the check does not apply.
- **STL-008** `approved tree`: the tree of the release commit SHALL equal the tree of the approved commit
  (`VER-038`).
- **STL-009** `version order`: the version SHALL be higher than every release tag that the release commit
  contains, in the order of *Semantic Versioning* 2.0.0. Without such a tag the check does not apply.
- **STL-010** `changelog`: `CHANGELOG.md` of the release commit SHALL hold a section of the version as its first
  version section, with a valid date `YYYY-MM-DD` and content other than headings. The version section below it
  SHALL be of a lower version.
- **STL-011** `version metadata`: where `pyproject.toml` (`project.version`), `Cargo.toml` (`package.version`), or
  `package.json` (`version`) in the repository root states a version, it SHALL be the version without `v`; in
  `pyproject.toml` the short form of Python (`1.0.0rc1`) is equal. A `package.json` with `private: true` is not
  compared. If no file states a version, the check does not apply.
- **STL-012** `release content`: against its parent, the release commit SHALL change only `CHANGELOG.md` and
  metadata files (`GIT-035`). For a commit without a parent the check does not apply.
- **STL-013** `release candidate`: a final version SHALL differ from its highest candidate `<version>-rc.<N>` only
  in `CHANGELOG.md` and metadata files (`GIT-044`). A candidate that was merged but has no tag in the clone SHALL
  be a finding. Without a candidate, or for a prerelease, the check does not apply.
- **STL-014** `approver`: with `approval.mode = "second-person"` in `standards.toml` of the release commit, the
  approver SHALL be in `approval.approvers` (`GIT-052`). An unreadable `standards.toml` or an unknown
  mode SHALL be a finding.
- **STL-021** `checks`: where `standards.toml` of the release commit has the project table, the release SHALL have a proof
  that `standards-check-matrix@v1` accepts (`STP-011` to `STP-013`) for the tree of the release commit and for the
  occasion `release` on `main`, or `release-lts` on `lts/*`. The proof SHALL be read from the message of the release
  commit, or, with `--proof <file>`, from this file only. The project table, the exceptions, and the bundle
  are those that `STP-008` names. Each problem SHALL be a finding. If `standards.toml` breaks its schema in
  `checks` or `repository.exceptions`, this SHALL be the only finding of the check; errors elsewhere in the file do not
  matter here. Without
  the project table, or if `standards.toml` cannot be read (`STL-014`), the check does not apply; `--proof` is then ignored.

## Result

- **STL-015** If all checks pass and `--check` is absent, the command SHALL set an annotated tag on the release
  commit, with the message `tag-message`. With `--sign`, or where git is set to sign tags, git SHALL sign it. The
  command SHALL read the tag back; if git did not set it, or it points elsewhere, it SHALL report `git.tag` or
  `git.target`. A missing identity of git SHALL be `git.identity`. If `STL-021` accepted a proof, the message SHALL end
  with its lines, without a carriage return at their ends.
- **STL-016** The command SHALL change nothing but this tag. It SHALL contact no server.
- **STL-017** The output SHALL be `output.text`: the release commit and its line, each check with `ok`,
  `FAILED`, or `does not apply`, and after a tag was set the command that publishes it. Exit 0 only without a
  finding.
- **STL-018** All checks SHALL run, and every finding SHALL be printed in one run. The findings of `STL-004` and
  `STL-005` end the run at once, because the checks need the two commits.

## Rule in the standards

- **STL-019** The Git standard SHALL recommend this command for release tags, and SHALL say that the caller
  fetches before and that a person runs it where the agent may not push tags, and that a release
  of an older line is tagged from a checkout of that line. It SHALL stay a recommendation:
  the approval of a release needs a person as before (`GIT-074`).

## Quality

- Performance efficiency: for a history of 10,000 commits, the command finishes within 10 seconds on a computer
  that is at most five years old.
- Usability: each finding names the cause and the fix (`STA-046`).

## Security and data

- **Surfaces and trust boundaries:** new arguments, and content of the repository that git holds (commit titles,
  file names, `CHANGELOG.md`, `standards.toml`, metadata files, the proof). All of it is untrusted: it is parsed and
  compared, never run. Refs from arguments go to git after `--end-of-options`.
- **STL-020** The command SHALL switch off git hooks while git sets the tag. It SHALL print text of the repository
  and of arguments in findings only in escaped form, on one line.
- **STRIDE:** spoofing: a caller can name an approval that nobody gave; the tag names person and place, so it can
  be looked up. The same holds for a proof of checks that never ran. Tampering: `STL-008` finds a release that differs from the approved commit; an existing tag is
  never touched (`STL-005`). Repudiation: the tag holds approver, approved commit, and tree. Information
  disclosure: the name of the approver becomes as public as the tag; the help says so. Denial of service: the
  work grows with the history; git has a time limit (`STA-052`). Elevation of privilege: no content is run
  (`STL-020`, `STA-053`).
- **Data:** the name of the approver, the channel, and the names in the proof, in the tag. Class: that of the repository. A tag is kept as
  long as the repository (`GIT-039`), so the caller names a person who agrees to that, or a role.
- **Secrets, authentication, authorization:** none handled. The right to push tags is a control of the git host
  (`GIT-070`).
- **Cryptography:** git signs with the key of the user; the tool handles no key.
