# A code review can show that it left out no file

## In short

Who reviews a change, an agent or a person, can overlook files without anybody noticing. A new command makes the list
of changed files and checks afterwards that each of them was reviewed or left out for a stated reason.

## What changes

| Topic | Before | After |
|---|---|---|
| List of changed files | The reviewer picks what to read | Comes from git, complete |
| Files that were not read | Nobody knows | The check fails and names them |
| Findings | Free text | Place, concrete case, severity, and state; doubts are questions of their own |
| Changed behavior | Hidden among the findings, or missing | A list of its own, with before and after |

## What it looks like

![The empty record](design/empty.txt)

![A complete record](design/complete.txt)

![From the change to the checked record](diagrams/flow.toml)

## What you decide

| Point | What it means |
|---|---|
| A recommendation | Projects should use the command for reviews, but do not have to. |
| Open findings do not fail the check | The command checks that the review is complete. Whether a finding stops the merge is decided by the rules for reviews and by you. |
| Accepted risk | A reviewer can mark a file as reviewed without reading it. The command cannot see that. |
| Accepted risk: a wrong starting point | The list covers the change since the branch or commit that the reviewer names. If they name a later one, earlier files are missing. The output says which one was named. |
| Only committed work | Files that are not committed yet are not in the list. |
| Renamed files | They appear twice, as deleted and as added, so that the list never depends on how alike they are. |
| Nothing but skipped files | Does not pass. At least one file must have been reviewed. |
| A new commit needs a new record | It can be limited to what changed since the last review. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| Between the two commits that the output names, no changed file is left out without being named. | `STC-004`, `STC-008`, `STC-011` |
| A record of an older state does not pass for the present one. | `STC-007` |
| All files without an answer are shown in one run, with their repair. | `STC-008`, `STC-011` |
| The command changes nothing and contacts no server. | `STC-012` |

## The contract in prose

Reviews are often done by agents now. An agent that gets a long change reads some files closely, looks over others,
and does not say so. The result looks the same as that of a careful review.

The new command splits the work. The tool does what must be exact: it asks git which files the change has, and writes
an empty record with one entry for each. The reviewer does what needs judgment: read the files, and for each say
"reviewed", or "skipped" with a reason, such as "generated". Findings go into the same record. Each names the file and
a concrete case, so that others can follow it. Changed behavior stands apart from them, because an intended change is
no mistake but still has to be known.

Then the tool checks the record. It compares it with git again, so an entry cannot be deleted without being noticed.
It also compares the commits: a record for yesterday's state is no proof for today's. If files are missing, all of
them appear together. If all is there, the command prints a summary that fits into a pull request: what was skipped,
what was found or accepted, which questions remain, and what behaves differently.

The command does not say whether the change is good, and it cannot see how carefully somebody read. It makes gaps
visible that nobody could see before.
