# Release tags that always fit the approved release

## In short

After a release is merged, someone marks it with its version number, the tag. This was done by hand. A new command
checks the merged release first and then sets the tag.

## What changes

| Topic | Before | After |
|---|---|---|
| Finding the right commit | Looked up by hand | Found by the command |
| Comparison with the approved state | Left to the person or agent | Always, file by file |
| Changelog, version, last test version | Checked by eye | Checked by the command |
| Who approved, and where | Not in the tag | Part of the tag |

![After the merge, the caller updates the clone and runs release-tag. The command looks for the release commit. If there is none, it stops. It then runs nine checks. If one fails, it prints every finding and sets no tag. With --check it stops here. Otherwise it sets the annotated tag. If the caller may push tags, they push it. If not, a person runs the same command in their own clone and pushes it.](diagrams/flow.svg)

## To approve

| Point | What it means |
|---|---|
| Publishing stays by hand | The command never publishes. Where an agent may not do it, you run the same command yourself and publish. |
| A recommendation | Projects should use the command, but do not have to. |
| No skipping | A check cannot be switched off. For an exception, a person sets the tag by hand and writes down why. |
| Name in the tag | The name of the person who approved stays in the repository for good. |
| Accepted risk | The command believes the caller who names the approval. |

## Promises

| Promise | Kept by |
|---|---|
| A tag is set only on a release that equals the approved state. | `STL-008`, `STL-018` |
| The final version equals the last tested version, apart from changelog and version number. | `STL-013` |
| An existing tag is never moved. | `STL-005` |
| Every problem is shown at once, with its repair. | `STL-018` |
| The command changes nothing but the one tag. | `STL-016` |

## The contract in prose

A release is prepared on a branch of its own, approved by a person, and merged. Then a tag marks the exact state
that users receive. A published tag must never change, so a tag on the wrong commit costs a whole new version.

The new command takes the version, the approved commit, the name of the person who approved, and the place where
they did. It looks for the merged release in the copy of the repository, on the main branch and on the branches of
older supported versions. The title of a release is always the same, so the command needs no further hint.

Then it runs nine checks. The most important one compares every file of the merged release with the approved commit.
Others look at the order of versions, at the changelog and its date, at files that hold the version number, and at
the files that a release may change. If there was a test version, a so-called release candidate, the final version
must be equal to the last one. Where a project has a list of people who may approve, the name must be on it. Checks
that do not fit a project say so and do not count as passed.

If something is wrong, all problems appear together, each with its cause and its repair, and there is no tag. If all
is well, the tag is set in the own copy, and the command shows the line that publishes it. The command itself never
connects to a server. With one option it only checks. With another one, git signs the tag with the key of the user.

What the command cannot do: it cannot know whether the approval was really given. It writes down who gave it and
where, so anyone can look it up later.
