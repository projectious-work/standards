# standards-git-graph: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v10`. Roadmap item RM-39; idea
`docs/ideas/2026-12-24-git-graph-squash-merges.md`.

## Goal

Whoever reads the history of a repository sees what a squash merge was made of, also after the branch was
deleted.

## Scope and non-goals

In scope: the link from a squash merge to the commits of its pull request, on the existing history page.

- The page shows the number of the pull request, not the name of the deleted branch. Git does not keep that
  name; only the host knows it.
- The script does not fetch and asks no host.
- GitLab and Bitbucket are not covered. They keep the commits under other references or not at all, and their
  titles have another form.
- A clone of depth 1 shows its only commit without a parent, so that commit is not recognized.
- The rest of the page keeps its behavior and gets no specification here.

## Success criteria

- In this repository, every squash merge whose pull request exists on the host shows its commits after one
  fetch. The page itself shows it: each of these commits is a square.

## Assumptions and dependencies

- The host keeps `refs/pull/<n>/head` after the merge and ends the title of a squash merge with the number.
  GitHub does both by default; a person can change the title.
- `standards-architecture@v10` is frozen. The script stays one file beside `standards.py`.

## Decisions and alternatives

- **References instead of the interface of the host.** They need no access token and no connection from the
  script, and work the same on several hosts. The price is one `git fetch` by the user. Asking the host:
  rejected. It would also give the branch name, but break the offline rule and depend on one product.
- **A line in the graph and a list in the details.** The line shows where the branch began and how it ran
  beside others; the list answers the question quickly. A list alone would hide merges between branches.
- **A squash merge brings its branch along with `--branch`,** as a merge commit already does.
- **A number without a reference is not called a squash merge.** It can be the number of a ticket. The page
  only says how to fetch.
- **The commits come from the history, not from the text of the squash merge.** Hosts can copy the titles of
  the commits into the text, but people edit it.
- **No new option.** Whoever does not fetch the references gets the old picture plus one note. The note also
  counts numbers of tickets, because git cannot tell them apart.
- **Only commits on a branch or tag can be squash merges.** Otherwise anyone who opens a pull request could
  take a link away from the main line. The price: a squash merge into a branch that was deleted is not linked.

- **No fetch in partial clones.** Until now git could fetch missing changelogs in the background. The page then
  lacks them now, but the promise to work offline holds.

## Risks

| Risk | Level | Response |
|---|---|---|
| A commit is linked to the wrong pull request, because its title was written by hand | low | Only commits on a branch or tag, one per pull request, and the likeliest of several (`STG-003`, `STG-004`) |
| Many fetched pull requests make the page large | low | `--branch` loads only those that belong to it (`STG-006`); `--max-commits` limits the rest |
| A page with fetched pull requests is shared and shows more than the main line | low | The page has the class of the repository, and nothing is fetched without the user |

## Open points

None.

## Release and rollback

Nobody has to act, except users of a partial clone who want the changelogs on the page: they create it in a full
clone. Without a fetch, the page looks as before, apart from the note and the legend. With this
version the lines of the graph also lose their gaps between the rows. It is a minor version. To
take it back, install the previous release; to remove the fetched references, delete `refs/pull/` with git.

## Trace: architecture requirements to feature requirements

| STA | STG |
|---|---|
| `STA-041` | none; the script is copied as before |
