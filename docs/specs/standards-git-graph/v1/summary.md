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

## What you decide

| Point | What it means |
|---|---|
| Number instead of name | The page shows the pull request number, not the name of the deleted branch. |
| Asking the host directly is rejected | It knows the branch name, but the script would need access and a connection. |
| Hosts | It works with GitHub, Gitea, and Forgejo, not with GitLab or Bitbucket. |
| Note for everyone | If numbers in titles have no fetched pull request, a note names the command, also where the numbers are tickets. |
| Limits | A squash merge into a branch that was deleted gets no link. Fetched commits count towards the maximum number of commits on the page. |
| Something stops working | In a partial clone, a copy without all file contents, git no longer fetches missing changelogs in the background. The page leaves them out. |
| Accepted risk | A title written by hand can name the wrong pull request. Only the common cases are excluded. |
| Accepted risk | A page you pass on contains the fetched commits, also those of open work. |

## What you or others have to do

| Who | What to do |
|---|---|
| Those who want to see the branches | Run `git fetch origin '+refs/pull/*/head:refs/pull/*/head'` once, and again for newer pull requests. It fetches all of them, also abandoned ones, and they stay in the copy. |
| Users of a partial clone who want the changelogs on the page | Create the page in a full clone |
| All others | Nothing |
| Those who want to go back | Install the previous release of the standards |

## Promises

| Promise | Kept by |
|---|---|
| You see which commits a squash merge came from. The newest 100 are listed, each with a way to it. | `STG-007`, `STG-011`, `STG-012` |
| If the commits were not fetched, the page says so and names the command. | `STG-015` |
| If the history is cut off, the list says that it may be inexact. | `STG-013` |
| The page works offline, and creating it changes nothing in the repository. | `STG-016` |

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
