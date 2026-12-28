# Release tags only with a proof of the checks

## In short

A command checks a merged release and marks it with its version number, the tag. Now it also looks for the proof that
the checks of the release ran. Without this proof there is no tag, if the project uses the new table of checks.

## What changes

| Topic | Before | After |
|---|---|---|
| Checks of the release | The command does not look at them | It needs a complete proof for exactly these files |
| A release that was merged without the proof | Not noticed | No tag; the proof can be handed in as a file |
| What the tag records | Who approved what, and where | Also the result of each check |
| Projects without the table | Nine comparisons | The same, the tenth does not apply |

## What it looks like

![A tag is set](design/tag-set.txt)

![A check fails](design/check-fails.txt)

## What you decide

| Point | What it means |
|---|---|
| Only with the table | A project that does not set up the table gets its tags as before. |
| No skipping | None of the ten comparisons can be switched off. For an exception, a person sets the tag by hand and writes down why. |
| Names in the tag | If a person let a check be skipped, their name stands in the tag for good. A role is enough. |
| Accepted risk | The command believes the proof, as it believes the caller who names the approval. |
| Open decisions | None. |

## Promises

| Promise | Kept by |
|---|---|
| A tag is set only on a release that equals the approved state. | `STL-008`, `STL-018` |
| The final version equals the last tested version, apart from changelog and version number. | `STL-013` |
| With the table, a release without a complete proof gets no tag. | `STL-021` |
| An existing tag is never moved. | `STL-005` |
| Every problem is shown at once, with its repair. | `STL-018` |
| The command changes nothing but the one tag. | `STL-016` |

## The contract in prose

A release is prepared on a branch of its own, approved by a person, and merged. Then a tag marks the exact state
that users receive. A published tag must never change, so a tag on the wrong commit costs a whole new version.

The command takes the version, the approved commit, the name of the person who approved, and the place where
they did. It looks for the merged release in the copy of the repository, on the main branch and on the branches of
older supported versions. The title of a release is always the same, so the command needs no further hint.

Then it runs ten checks. The most important one compares every file of the merged release with the approved commit.
Others look at the order of versions, at the changelog and its date, at files that hold the version number, and at
the files that a release may change. If there was a test version, a so-called release candidate, the final version
must be equal to the last one. Where a project has a list of people who may approve, the name must be on it. New is the last
one: if the project uses the table of checks, the release needs a proof of them, for exactly these files. Checks
that do not fit a project say so and do not count as passed.

If something is wrong, all problems appear together, each with its cause and its repair, and there is no tag. If all
is well, the tag is set in the own copy, and the command shows the line that publishes it. The command itself never
connects to a server. With one option it only checks. With another one, git signs the tag with the key of the user.

The proof normally stands in the message of the merged release. If somebody forgot it there, it can be named as a file.
In both cases it is copied into the tag.

What the command cannot do: it cannot know whether the approval was really given, or whether the checks really ran. It writes down who gave it and
where, so anyone can look it up later.
