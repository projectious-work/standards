# The tool behind the standards: a page that follows the content

## In short

The tool of the standards makes the page for each approval. It now chooses the parts of the page by a rulebook,
draws the diagrams itself, and takes the look from a file that each company can replace.

## What changes

| Topic | Before | After |
|---|---|---|
| Parts of the page | Fixed in the program | A rulebook in a file of the standards |
| Diagrams of a contract | The agent draws them, the tool only shows them | The tool draws them from data |
| Look of the page | Fixed in the program | A file: neutral by default, or your own |
| Inside the tool | One building block for the page | Two more, for the look and for the pictures |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| The tool draws | This replaces the decision of the last version that the tool draws no diagrams. Automatic placing of the boxes is rejected; the author places them. |
| New setting | A project can name the file with its look in its settings. A company style sheet is rejected, because it could hide content. |
| Stricter check | A new contract without the answers fails. This belongs to the same major release as the page itself. |
| Open questions | Three older ones on records, templates, and a licence. They do not affect this change. |
| Accepted risks | Own drawing code can have errors in rare arrangements. A prepared typeface could mislead, so changes of a look are reviewed. |

## What you or others have to do

| Who | What to do |
|---|---|
| Authors of new contracts | Give the answers and the pictures as data; the check says what is missing |
| Companies with their own copy of the standards | Take over the two new data files, or there is no page |
| Everybody else | Nothing |

## Promises

| Promise | Kept by |
|---|---|
| The tool still works without a network and without further programs. | `STA-001`, `STA-002`, `STA-070` |
| The page runs nothing and loads nothing, whatever a contract or a theme contains. | `STA-066`, `STA-068` |
| The standards contain no brand of a company. | `STA-071` |
| Contracts approved earlier cause no new errors. | `STA-067` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits
exist is written in files, not in the program. The tool reads them, creates the guides for agents, installs a
release in another repository, and checks both. It is written as a tree of small modules and delivered as one
file, so that a repository only has to copy it.

It never opens a connection, never runs content of a repository, and never writes outside the place it was
asked to work on. The same input always gives the same output. Each error says where it is, what causes it,
and how to repair it.

The page for an approval now follows the same idea: what can differ is data. A rulebook says which parts a page
can have, which question brings each of them, and which parts belong together. A theme says which colors,
typefaces, and logo it has. The program only knows how each part is shown.

It also draws the diagrams of a contract. The author writes which boxes there are, where they stand, and what
connects them, and the tool turns this into a picture. It refuses an arrangement that would be hard to read.

Everything on the page counts as untrusted, because anyone who changes the repository can write it. So text is
made harmless, images are only shown, a theme can only hold values of a fixed form, and the browser is told to run
and load nothing.
