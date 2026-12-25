# The history page shows what is behind a squash merge

## In short

A squash merge turns all commits of a branch into one, and once the branch is deleted, nobody sees them any
more. The history page will show them again.

## What changes

| Topic | Before | After |
|---|---|---|
| Squash merge in the graph | An ordinary dot | A square with a dashed line to the commits of its branch |
| Details of a squash merge | Its own text | Also the number of the pull request and a list of its commits |
| Preparation | None | One command that fetches the commits; the page names it |

## What it looks like

![An invented shop: each squash merge now has its branch beside it](design/history.png)

## Options with pros and cons

Git forgets the branch of a squash merge. The question was where the page gets its commits from.

### Fetch with git (recommended)

You fetch the commits of all pull requests with one git command. The script reads them from your copy.

![The history of the invented shop. The last commit of each branch carries a label such as pull/42.](design/option-fetch.png)

- For: Needs no access token
- For: Works the same with several hosts
- Against: One extra command
- Against: Shows a number, not the name of the branch
- Connection of the script: none
- Hosts: GitHub, Gitea, Forgejo

### Ask the host directly

The script asks the host for each pull request while it creates the page.

![The same history. The last commit of each branch carries the name of the branch, such as feat/invoice.](design/option-host.png)

- For: Shows the name of the branch
- For: No extra command
- Against: Needs an access token
- Against: Each host needs its own code
- Connection of the script: for every page
- Hosts: one at first

## What you decide

| Point | What it means |
|---|---|
| Fetch with git instead of asking the host | The page shows the pull request number, not the name of the deleted branch. |
| One extra command | You run it before, and again for newer pull requests. It fetches all of them, also abandoned ones, and they stay in your copy. |
| Hosts | It works with GitHub, Gitea, and Forgejo, not with GitLab or Bitbucket. |
| Lines in the graph and a list | A list alone would be simpler, but hide how a branch ran. It is rejected. |
| Note for everyone | If numbers in titles have no fetched pull request, a note names the command, also where the numbers are tickets. |
| A page for the main line only | It now also contains the branches of its squash merges, once they are fetched. They count towards the maximum number of commits. |
| Limit | A squash merge into a branch that was deleted gets no link. |
| Accepted risk | A title written by hand can name the wrong pull request. Only the common cases are excluded. |
| Accepted risk | A page you pass on contains the fetched commits, also those of open work. |

## Status

| Step | State | Deviation |
|---|---|---|
| Contract | in progress | none |
| Code and tests | done | Written before the approval, as a trial; not on the main line |
| Merge | not started | none |

## Promises

| Promise | Kept by |
|---|---|
| You see which commits a squash merge came from. The newest 100 are listed, each with a way to it. | `STG-007`, `STG-011`, `STG-012` |
| If the commits were not fetched, the page says so and names the command. | `STG-015` |
| If the history is cut off, the list says that it may be inexact. | `STG-013` |
| The page loads nothing from the network, and creating it changes nothing in your repository except by writing the page. | `STG-016` |

## The contract in prose

The standards ship a small script that writes the history of a repository into one page. In our way of
working, every change reaches the main line as a squash merge. So the page shows a clean row of single
commits, but not how each of them came about.

GitHub keeps the commits of every pull request, even after the branch was deleted. One git command fetches
them. If they are there, the script connects the two sides: the title of a squash merge ends in the number of
its pull request, and git keeps the fetched commits under the same number.

In the graph a squash merge is then a square. A dashed line leads from it to the last commit of its branch,
and the branch runs beside the main line, as with an ordinary merge. The details list the commits, newest
first, and each one is a button that leads to its row. The last commit of a branch leads back to the squash
merge. Whoever creates the page for the main line only still gets the branches that belong to it, but no open
work.

A number in a title can also mean something else, for example a ticket. The script therefore links only what
fits: one commit per pull request, only from a branch or tag, never one that is itself part of it. Where the commits were not
fetched, nothing is claimed. The page shows the ordinary dot and names the command.
