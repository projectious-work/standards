# An approval page that follows the content of the contract

## In short

Today every approval page has the same parts. In future each contract answers 15 questions with yes or no, and the
page shows only what fits. The look comes from a separate file, so every company can use its own.

## What changes

| Topic | Before | After |
|---|---|---|
| Parts of the page | Always the same nine | Five are always there, up to 17 more follow from the answers, one shows the review |
| Diagrams | Drawn by the agent as Mermaid pictures | Drawn by the tool from data, always in the same clear form |
| Look | Fixed in the tool | One file with colors, typefaces, and logo |
| The contract on the page | Runs into the rest of the page | Has a marked beginning and end and numbered sections |

![The top of the new page: a line that says this is a draft, a title, one paragraph, and four boxes with key figures on a light background. Below, the first part with a table that compares before and after, and the table of contents at the side in groups with their own headings.](design/page-company.jpg)

## To approve

| Point | What it means |
|---|---|
| Rulebook with questions | Without all 15 answers there is no page. Showing everything, or letting the agent choose, was rejected. |
| New format | It comes with the same major release, so nobody has to change twice. |
| Drawings as data | The author places each box by hand; Mermaid files are no longer accepted in new contracts. On GitHub you see data, no picture. |
| Two stages | Parts that you operate, such as a prototype, come later, because they need program code in the page. |
| Accepted risks | A wrong no hides a part; a reviewer checks the answers, and the page lists them all. The tool may refuse a rare but good drawing. A prepared typeface could mislead; changes of a theme are reviewed. |

## Promises

| Promise | Kept by |
|---|---|
| You always find changes, look, open points, risks, and your decisions first. | `STV-021`, `STV-053` |
| The page tells you what it leaves out and why. | `STV-067` |
| A picture is readable: no text outside its box, no line through a box. | `STV-061` |
| Another theme leaves text and order as they are. | `STV-063` |
| Colors that are hard to read are refused. | `STV-065` |
| You see where the contract begins and ends, and that only this part is approved. | `STV-024` |
| The page works offline, loads nothing, and runs no program code. | `STV-029`, `STV-030` |

## The contract in prose

The first version of this contract gave every approval page the same parts in the same order. A trial showed that
this makes pages long, and that a reader does not see where the contract itself begins. This version turns the
fixed page into a rulebook.

The rulebook is a list of parts. Five of them are on every page. Each of the others has a question, such as "Does
it add a connection, a port, or a zone?" The author of a contract answers all questions in one place. A yes brings
the part, and sometimes further ones: whoever changes the inside of a building block must also show the block in
its surroundings. The check reports a part that is missing, and also one that is there although the answer is no.

The answers decide what a reader does not see, so they need care. For the questions that bring a diagram, and
for the one about things that stop working, a no needs a reason. A second agent checks every answer; for a small
change that you asked for yourself, the author does. And the page itself ends its details with the list of all
questions and answers.

Diagrams of a contract are no longer written in a diagram language and drawn elsewhere. The author writes down
which boxes there are, where they stand, and what connects them. The tool draws them, and it refuses a drawing in
which a line would run through a box or two boxes would lie on each other. New things have a thicker frame. The
same connections stand below as a table, for people who cannot see the picture.

The look is separate. One file, the theme, names 21 colors by their role, each for a light and a dark screen,
the typefaces, and a logo. The standards contain only a neutral theme. A company puts its own into its repository
and names it in the settings. The tool measures the contrast and refuses a theme that is hard to read. A theme can hold
only such values, no rules. Because a typeface or a logo can still mislead, a change of a theme is reviewed, and
each page names the theme it was made with.

The rest stays as it was. The page is one file that loads nothing and runs nothing. It shows the old and the new
text of each requirement that changed. The contract has a fingerprint, so that an approval belongs to exactly one
text. The person approves in their own words. Contracts that are already approved stay valid, and a page can still
be made from them.
