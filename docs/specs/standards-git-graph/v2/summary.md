# The history page looks like your company and works on a phone

## In short

One command writes the history of a repository into a page. This page gets the look of your company, fewer and
clearer colors, a drawn legend, and a layout for phones.

## What changes

| Topic | Before | After |
|---|---|---|
| Look | Fixed colors of the script | Colors, typefaces, and logo of your company, or a neutral look |
| Colors in the graph | Up to eight, without a meaning | Two: the main line and everything else |
| Legend | Three lines of text | Drawn marks with a word each; the keys are folded |
| On a phone | Most titles cut after two words | Two lines for each commit, filters folded |

## What it looks like

![An invented shop with the neutral look](design/history.png)

![The same history on a phone](design/phone.png)

![The same history with the look of an invented company](design/history-company.png)

## What you decide

| Point | What it means |
|---|---|
| Two colors | You see the main line at once. You no longer tell two neighboring branches apart by color, only by place and label. |
| The script needs the tool beside it | A copy of the script alone stops working and says why. |
| No page without a valid look | An error in the file with the look, or in the settings that name it, stops the command. A page in other colors would hide the error. |

## Status

| Step | State | Deviation |
|---|---|---|
| Contract | in progress | none |
| Code and tests | done | Written before the approval, as a trial; not on the main line |
| Merge | not started | none |

## What you or others have to do

| Who | What to do |
|---|---|
| Whoever installs the release | Nothing |
| Whoever copied the script alone | Install the release, which brings everything it needs |
| Whoever wants the look of the company | Name the file with the look in the settings of the repository, once |

## Promises

| Promise | Kept by |
|---|---|
| Squash merges, their branches, and their lists stay as they are. | `STG-007`, `STG-011` |
| Nobody needs to see colors to read the graph. | `STG-020` |
| The page can be read on a small phone, in light and dark. | `STG-018`, `STG-022` |
| The page loads nothing from the network. | `STG-016` |

## The contract in prose

The standards ship a small script that writes the history of a repository into one page. Since the last version,
this page also shows which commits a squash merge came from: the merge is a square, and a dashed line leads to the
commits of its branch. All of this stays.

New is the look. A company describes it once in a file, with colors, typefaces, corners, and logo, and the settings
of a repository name this file. The approval page already uses it. Now the history page takes it from the same place
and names it at the end. Without such a file, the page has a neutral look.

The graph now has two colors. The main line has one of them and keeps it from top to bottom, everything else has the
other. The shapes stay: dot, square, diamond, ring, and triangle, and the legend shows each of them as a drawing.

On a phone each commit has two lines, first its title, then its hash and date. The filters are folded away until
someone needs them.

The script gets the look from the tool of the standards, which lies beside it after every install. If the tool is
missing or the look has an error, there is no page, only a message that says what to do.
