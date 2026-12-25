# The history page shows what is behind a squash merge

## In short

A squash merge turns all commits of a branch into one, and once the branch is deleted, nobody sees them any
more. In future the history page shows these commits again.

## What changes

| Topic | Before | After |
|---|---|---|
| Squash merge in the graph | An ordinary dot | A square with a dashed line to the commits of its branch |
| Details of a squash merge | Only its own text | Also the number of the pull request and a list of its commits |
| Preparation | None | One command that fetches the commits; the page names it if it was not run |

![The tab History of an invented shop. Three squash merges on the main line are squares. A dashed line leads from each square to the last commit of its pull request, and the commits of the branch stand below it on a line of their own. The details of pull request 42 are open and list its three commits as buttons.](design/history.png)

## To approve

| Point | What it means |
|---|---|
| One extra command | The page fetches nothing itself. Whoever wants to see the branches runs the command first. |
| Number instead of name | The page shows the pull request number. The name of a deleted branch is known only to the host. |
| Hosts | It works with GitHub, Gitea, and Forgejo, not with GitLab or Bitbucket. |
| Accepted risk | A title written by hand can name the wrong pull request. The page excludes the common cases, not all. |

## Promises

| Promise | Kept by |
|---|---|
| You see which commits a squash merge came from and can jump to each of them. | `STG-007`, `STG-011` |
| If the commits are missing, the page says so and names the command. | `STG-015` |
| If the history is cut off, the list says that it may be inexact. | `STG-013` |
| The page works offline, and creating it changes nothing in the repository. | `STG-016` |

## The contract in prose

The standards ship a small script that writes the history of a repository into one page. In our way of
working, every change reaches the main line as a squash merge. So the page shows a clean row of single
commits, but not how each of them came about.

GitHub keeps the commits of every pull request, even after the branch was deleted. One git command fetches
them. If they are there, the script connects the two sides: the title of a squash merge ends in the number of
its pull request, and the fetched commits carry the same number.

In the graph a squash merge is then a square. A dashed line leads from it to the last commit of its branch,
and the branch runs beside the main line, as with an ordinary merge. The details list the commits, newest
first, and each one is a button that leads to its row. The last commit of a branch leads back to the squash
merge. Whoever creates the page for the main line only still gets the branches that belong to it, but no open
work.

A number in a title can also mean something else, for example a ticket. The script therefore links only what
fits: one commit per pull request, never a commit that is itself part of it. Where the commits were not
fetched, nothing is claimed. The page shows the ordinary dot and names the command.
