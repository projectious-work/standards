# standards-git-graph: overview (feature, v2)

Non-normative. Basis: `standards-architecture@v12`. Roadmap items RM-39 (v1) and RM-51 (v2); ideas
`docs/ideas/2026-12-24-git-graph-squash-merges.md` and `docs/ideas/2026-12-25-pages-of-commands.md`.

## Goal

Whoever reads the history of a repository sees what a squash merge was made of, also after the branch was
deleted. The page has the look of the company and can be read on a phone.

## Scope and non-goals

In scope: the link from a squash merge to the commits of its pull request (v1), and the look of the page (v2).

- The page shows the number of the pull request, not the name of the deleted branch. Git does not keep that
  name; only the host knows it.
- The script does not fetch and asks no host. In a partial clone git can fetch missing files by itself, as before.
- GitLab and Bitbucket are not covered. They keep the commits under other references or not at all, and their
  titles have another form.
- A clone of depth 1 shows its only commit without a parent, so that commit is not recognized.
- Filters, the lists of releases and specifications, and the options keep their behavior and get no specification
  here.
- The page is not a command of `standards.py`, and it gets no switch between light and dark; the browser decides.

## Success criteria

- In this repository, every squash merge whose pull request exists on the host shows its commits after one
  fetch. The page itself shows it: each of these commits is a square.
- With the neutral theme and with one of a company, an automatic check of accessibility finds nothing at 320, 390,
  and 1440 CSS pixels in both appearances.

## Assumptions and dependencies

- The host keeps `refs/pull/<n>/head` after the merge and ends the title of a squash merge with the number.
  GitHub does both by default; a person can change the title.
- `standards-architecture@v12` is frozen. The script stays one file beside `standards.py`, and an install brings
  both.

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

- **Two colors instead of eight.** Eight colors had no meaning, and few of them would fit every theme. The main line
  is what a reader looks for. Rejected: one color for each branch, because a color then comes back for another branch.
- **The look comes from `standards.py`.** An own reader of the theme in the script: rejected in
  `standards-architecture@v12` (D-23).
- **No fallback without `standards.py`.** A page with fixed colors would hide that the installation is incomplete.
- **Two lines for each commit on a phone.** One line, as before, cut most titles after two words. A table that
  scrolls sideways: rejected, the title and the date are then never visible together.
- **Filters folded on a phone,** because they moved the history below the first screen.

## Risks

| Risk | Level | Response |
|---|---|---|
| A commit is linked to the wrong pull request, because its title was written by hand | low | Only commits on a branch or tag, one per pull request, and the likeliest of several (`STG-003`, `STG-004`) |
| Neighboring branches have the same color and are mistaken for each other | low | They stand in different places, and each last commit has its badge |
| Someone copied the script alone and gets an error | low | The message names the fix (`STG-024`) |
| Many fetched pull requests make the page large | low | `--branch` loads only those that belong to it (`STG-006`); `--max-commits` limits the rest |
| A page with fetched pull requests is shared and shows more than the main line | low | The page has the class of the repository, and nothing is fetched without the user |

## Open points

None.

## Release and rollback

Whoever installs the release has to do nothing. Whoever copied `git-graph.py` alone
installs the release, which brings the script, the tool, and the neutral theme. Whoever wants the look of the company names the theme
in `standards.toml`. It is a minor version. To take it back, install the previous release.

## Trace: architecture requirements to feature requirements

| STA | STG |
|---|---|
| `STA-041` | none; the script is copied as before |
| `STA-068` | `STG-016` |
| `STA-071` | `STG-019`, `STG-020` |
| `STA-074` | `STG-024` |
