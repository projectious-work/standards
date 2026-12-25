# Approval pages that you can operate

## In short

Until now you read an approval page. In future you can also try a prototype on it, turn switches, set texts and
numbers, and put tasks in order. At the end stands one text with your choices, which you copy into your reply.

## Key figures

| Figure | What it says |
|---|---|
| 4 parts | are new, each only if the content calls for it |
| 1 text | holds all your choices |
| 0 | connections: the page sends and saves nothing |

## What changes

| Topic | Before | After |
|---|---|---|
| Behavior and movement | Still pictures | A prototype to try |
| Switches | Described in words | A picture for on and for off, and you choose the start value |
| Texts and numbers | You write what should change | You set them and see the effect at once |
| Order of work | A list | A board: Now, Next, Later, Not |
| Program code on the page | None | Only on pages with such a part |
| Comments on claude.ai | Blocked by the page itself in a trial | Possible |

## What it looks like

![The end of the page with your choices](design/decide-after.png)

![Prototype](design/prototype.png)

![Switches](design/switches.png)

## Options with pros and cons

The question was how a prototype works.

### Own program, shut off (recommended)

The prototype is a small program. The browser runs it in a sealed frame inside the page.

- For: Shows real movement and every interaction
- For: Agents can write it without a new language
- Against: Code of a contract runs in your browser
- Against: A faulty program can freeze the page
- Movement can be judged: yes
- Effort per prototype: medium

### Pictures to click through

A click leads from one picture to the next.

- For: No code of a contract runs
- Against: Shows no movement
- Against: Needs a picture of every state
- Movement can be judged: no
- Effort per prototype: medium

## What you decide

| Point | What it means |
|---|---|
| Program code on the page | Pages with one of the four parts contain one fixed script of the tool. All others stay without. |
| Prototype with its own program | It runs only after you choose *Start*, and shut off. Pictures to click through are rejected; you chose this on the sample page. |
| Your changes are no approval | If you change something, the contract is adapted first, and you get a new page. |
| Four new questions may stay open | So nobody has to change a contract in work. A second agent points out a missing answer, but that blocks nothing. |
| Looser protection on claude.ai | There the page leaves it to the service which scripts run. Otherwise comments do not work. |
| Accepted risk: a faulty prototype | It can freeze the page or show something wrong inside its frame. |
| Accepted risk: a malicious prototype | In Firefox and Safari it could contact an address and so give away what you have set, but never the content of the page. A second agent reads its program first. |

## Terms and idea explained

A **prototype** is a small sample that behaves like the later product but does nothing real.

A **sealed frame** is a window inside the page. The browser lets the program in it run, but it cannot read or change the
page around it, open other pages, or load and send files.

An example: a contract says that a deleted note can be brought back for 6 seconds. You choose *Start*, delete a
note, and find 6 seconds too short. You set 10; the prototype now waits 10 seconds. You copy the text at the end into your
reply. The agent writes 10 seconds into the contract and shows you the new page, which you approve.

## Promises

| Promise | Kept by |
|---|---|
| You see the proposal first and can always go back to it. | `STV-072` |
| Changed choices never count as an approval. | `STV-080` |
| A prototype cannot read or change the page, and cannot load or send files. | `STV-074` |
| The page saves and sends nothing. | `STV-029`, `STV-078` |
| Everything works with the keyboard, and the proposal can be read without a script and in print. | `STV-072`, `STV-079` |
| Pages without such a part contain no program code. | `STV-030` |

## The contract in prose

Version 2 of this contract made the approval page follow the content of a contract. Everything on it was there to
be read. This version adds four parts that the reader operates. Like the other parts, each belongs to a question,
such as "Can something be switched on and off?", and appears only if the author answers with yes. These four
questions may stay unanswered, so that contracts in work do not suddenly fail their check.

The prototype is a small program with invented data. The page shows a still picture first. When the reader chooses
*Start*, the program runs in a sealed frame. There it has no access to the page or to stored data. It can open no
window and can neither load nor send files. One gap stays: in some browsers a program can contact an address and hide
in it what you have set. So a second agent reads every program before you see the page. A prototype explains the contract; where both differ, the contract applies.

The part for switches shows for each one what users see when it is off and when it is on, and when the switch will be
removed. The reader chooses the start value. The part for texts and numbers has an input for each value and shows
examples beside it, for instance with a very long name. If there is a prototype, it uses the values set. The board for
the order of work has four columns, and each task can be moved by mouse or keyboard.

All these parts start with what the contract proposes. Under "What you decide" stands one text with all choices. It says
for each whether it is as proposed or changed, and names the fingerprint of the contract. The page saves and sends
nothing, so the reader copies this text. If something was changed, the agent first puts it into the contract, has it
checked again, and shows a new page. So a person never approves a text they have not seen.

Such a page needs program code. It is one script of the tool, the same on every page. Text of a contract is never run,
except the program of a prototype in its frame. A page without one of these parts contains no script at all. The
browser gets a list of the allowed scripts with the page and refuses every other one.

Services such as claude.ai add scripts of their own, for comments for example. The strict list blocks them. For these
services the page can be made with an option that leaves this choice to the service. The frame of the
prototype stays sealed there too.
