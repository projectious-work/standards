# All pages of the standards share one look

## In short

The standards make three kinds of pages: the approval page, the charts for the choice of AI models, and the
history of a repository. So far only the approval page takes the look of your company. Now all three do.

## What changes

| Topic | Before | After |
|---|---|---|
| Charts for the choice of models | Fixed colors in the program | Colors, typefaces, and logo from the theme |
| History page | Fixed colors in the script | The same theme |
| History script | Works on its own | Needs the tool of the standards beside it |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| Both scripts belong together | The history script asks the tool for the look. A second reader of the theme in the script was rejected, because two readers would drift apart. |
| History script stays a script | Making it a command of the tool was rejected for now, because everyone who calls it would have to change. |
| A lone copy stops working | Whoever copied only the history script gets a message that says what to do. |
| No page with a wrong look | If the settings or the file with the look have an error, there is no page. Until now, unreadable settings gave the neutral look. |
| A new look makes charts old | Whoever changes the theme draws the charts again. A check reminds, and does not fail. |
| Open questions | Three older ones on records, templates, and a licence. They do not affect this change. |

## Status

| Step | State | Deviation |
|---|---|---|
| Contract | in progress | none |
| Code and tests | done | Written before the approval, as a trial; not on the main line |
| Merge | not started | none |

## What you or others have to do

| Who | What to do |
|---|---|
| Whoever copied the history script alone | Install the release, which brings both files |
| Whoever has charts in a repository | Draw them once after the update |
| Everyone else | Nothing |

## Promises

| Promise | Kept by |
|---|---|
| Your company changes its look in one file, and all pages follow. | `STA-071` |
| Without an own theme, the pages have a neutral look. | `STA-071` |
| The history script never runs code from the repository that it shows. | `STA-074` |
| All of it still works without a network. | `STA-002`, `STA-061`, `STA-074` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool installs a release in another repository, creates the
guides for agents, checks both, and makes pages for people.

A company describes its look in one file, the theme: colors, typefaces, corners, and logo. The settings of a
repository name this file. The tool checks that the colors have enough contrast. Until now only the approval page
used it. The charts and the history page had colors of their own.

Now the charts take the theme as a further input. The same data and the same theme still give the same files, byte
for byte. Beside the tool lies a small script that shows the history of a repository. It gets the look from the
tool instead of reading the theme itself. So there is one place that knows the form of a theme. If the tool is
missing, the script says so and writes nothing. It only uses the tool in its own directory, never a file from the
repository that it shows. At the bottom, each page names the theme it was made with.
