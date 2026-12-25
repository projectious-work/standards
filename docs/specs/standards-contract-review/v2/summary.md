# Approval pages that follow the content of the contract

## In short

Today every approval page has the same parts. In future each contract answers 15 questions with yes or no, and the
page shows only what fits. The look comes from a separate file, so every company can use its own.

## Key figures

| Figure | What it says |
|---|---|
| 5 | parts are on every page |
| 17 | parts appear only when the content calls for them |
| 15 | yes-or-no questions control the choice |
| 1 file | holds the look of a company |

## What changes

| Topic | Before | After |
|---|---|---|
| Parts of the page | Always the same nine | Five are always there, the others follow from the answers |
| Diagrams | Pictures that the agent draws in a diagram language | Drawn by the tool from data, always in the same clear form |
| Look | Fixed in the tool | One file with colors, typefaces, and logo |
| The contract on the page | Runs into the rest of the page | Has a marked beginning and end and numbered sections |

## What it looks like

![The new page with the look of an invented company](design/page-company.jpg)

![The same page with the neutral look](design/page-neutral.jpg)

## Options with pros and cons

The question was who chooses the parts of a page.

### Always everything

Each page shows all parts, even empty ones. This is how version 1 works.

- For: Easy to build
- For: Nothing is forgotten
- Against: Long pages
- Against: Many parts without content
- Effort per contract: high
- Can be checked: yes

### The agent decides

The agent chooses freely for each page.

- For: Very flexible
- For: No rules needed
- Against: Every page looks different
- Against: Nobody notices what is missing
- Effort per contract: low
- Can be checked: no

### Rulebook with questions (recommended)

The contract answers fixed questions, and the answers decide what appears.

- For: Only what fits the content
- For: The tool can check the choice
- Against: Answering takes time
- Against: A wrong answer hides something
- Effort per contract: medium
- Can be checked: yes

## Plan

| Step | Result | When |
|---|---|---|
| Step 1: Approval | Both contracts are approved and frozen | first |
| Step 2: Implementation | The tool makes such pages; tests and a security test have passed | then |
| Step 3: Reading trial | Two people who do not know the contract understand the page in three minutes | before the release |
| Step 4: Release v5.0.0 | Everybody can use the parts to read | after the trial |
| Step 5: Release v5.1.0 | Parts that you operate, such as a prototype, with a contract of their own | later |

## What you decide

| Point | What it means |
|---|---|
| Five parts are always there | Changes, look, open points, risks, and decisions. Everything else depends on the content. |
| Each new contract answers 15 questions | Without all answers there is no page. Showing everything, or letting the agent choose, is rejected. |
| The tool draws the diagrams | New contracts no longer use a diagram language. The author places each box by hand. On GitHub you then see data, no picture. |
| The look is a file of its own | The standards hold only a neutral one. A project names the file of its company in the settings. |
| Two stages | Parts that you operate come later, because they need program code in the page. |
| Accepted risks | A wrong no hides a part; a second agent checks the answers, and the page lists them all. The tool may refuse a rare but good drawing. A prepared typeface could mislead; changes of a look are reviewed. |

## Terms and idea explained

The **rulebook** is a list of all parts that a page can have. Each part has a question, and a yes brings the part.
Some parts bring others with them.

An example: a contract changes how customer data is stored. The author answers one question, "Is data stored for the
first time or in a new way?", with yes. The rulebook then asks for a picture of the data and for the steps that others
have to take. If one of them is missing, the tool reports an error, and you never see an incomplete page.

The **theme** is the file with the look: colors, typefaces, and a logo. It holds no text and no order, so another look
never changes the content.

## What you or others have to do

| Who | What to do |
|---|---|
| Authors of new contracts | Answer the 15 questions and fill the parts that follow |
| Owners of approved contracts | Nothing; they stay valid, and a page can still be made from them |
| Companies with their own look | Add one file and name it in the settings; without it the neutral look applies |
| Those who want to go back | Stay on the previous release of the standards |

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
which a line would run through a box or two boxes would lie on each other. New things have a thicker frame and the word "new". The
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
