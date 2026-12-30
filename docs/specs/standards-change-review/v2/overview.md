# standards-change-review: overview (feature, v2)

Non-normative. Basis: `standards-architecture@v19`. Roadmap item RM-79.

## Changes from v1

The record also names each place where a change touches a test or a check. The reason is a comparison with the program
Skylos on 2026-12-30: `GIT-076` asks for a second approval of a weakened test, but whoever approves had to notice it.
The owner chose this proposal on 2026-12-30, with all supported languages from the start.

## Goal

Whoever relies on a review can see which files of the change were read, which were not and why, and
which tests and checks the change touches.

## Scope and non-goals

In scope: changes that are committed, compared with the branch they go to.

- The command reviews nothing, starts no agent, and gives no verdict on the change.
- It does not see whether a file was really read, or whether a finding is right.
- It does not replace the security review and its findings list (`SEC-020` to `SEC-024`).
- It does not say whether a touched test got weaker. It names the place, and a reviewer judges.
- It runs no test and measures no coverage; that is part of the checks (`VER-064`).
- It does not list the callers of a changed function (`VER-049`); that needs a parser for each language.

## Success criteria

- The next ten reviews of pull requests in this repository use the record. The development note of RM-62 says how
  often the check found a gap. If it never does, the command is questioned again.

- The same ten reviews show how many places had an answer other than `harmless`, and how many places a change has on
  average. With more than ten on average, the kinds are questioned again.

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

- **Text patterns, not a parser for each language.** One small program covers all 15 languages, and a file that does not
  parse is compared too. A trial on 2026-12-30 found all planted cases in all languages. A parser for each language:
  rejected, only Python's is in the standard library. Installing Skylos: rejected, it brings more than 70 packages, and
  it cannot compare tests in Rust, C, and C++ yet.
- **The patterns are data of the bundle.** A new language guide needs an entry, not new code, and the lint asks for
  it. In the program: rejected, `STA-006`.
- **A place, not a verdict.** Whether another expected value is a repair or a trick cannot be seen in the text. A
  verdict: rejected, it would be wrong too often and then be ignored.
- **One entry for each file and kind,** with the names inside. One for each test: rejected, a large change would have
  hundreds.
- **A moved test is no place, but it has to stay among the tests.** In another folder, the test runner may no longer
  find it, and the change would look like a harmless move.
- **`harmless` needs no second approval.** Most places are ordinary work. In the trial, 241 of 1,040 changes to 13
  public projects touched a test or a check. An approval for each of them: rejected.
- **All kinds have to be answered.** Open findings do not stop the check, but these do: `GIT-076` is a required rule.

## Risks

| Risk | Level | Response |
|---|---|---|
| A reviewer marks files as reviewed without reading them | medium | Accepted and stated in the summary. Findings need a concrete case, and a sample can be read again |
| Filling in a long list becomes routine | medium | The success criteria ask whether the check finds gaps |
| Reviewers mark every place as harmless without looking | medium | The summary shows each with its reason, in the pull request; the success criteria count them |
| A test is weakened in a way that the patterns do not see | medium | Accepted and stated in the summary; the review of the diff remains |
| A pattern reports too much in a style that was not tried | low | The data is corrected in one line; a wrong place costs one answer |
| Many generated files make the record long | low | Each needs a reason, but a script or an agent can fill in the same reason for all of them |
| Someone names a later commit with `--base`, and the list is too short | medium | Accepted and stated in the summary: the command cannot know the right branch. The output names the branch or commit that was given; a name with two meanings is an error (`STC-002`) |

## Open points

None.

## Release and rollback

The command stays optional, so the release is minor. A record made with the older release has to be made again if the
change has a place. To go back, a repository installs the previous release; records are not kept, so nothing remains.

## Trace: architecture requirements to feature requirements

| STA | STC |
|---|---|
| `STA-076` | `STC-001` to `STC-012`, `STC-014` to `STC-018`, `STC-020` to `STC-024` |
| `STA-083` | `STC-019` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-052` (concept) | `STC-001` to `STC-024` |
