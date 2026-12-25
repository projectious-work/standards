# The approval page may contain program code, within narrow limits

## In short

The tool of the standards makes the approval page. So far this page contains no program code at all. In future it may
contain some, if there is something to try or to set, and only what is named here.

## What changes

| Topic | Before | After |
|---|---|---|
| Approval page with something to operate | Not possible | Contains one fixed script of the tool |
| Approval page only to read | No program code | No program code |
| Prototype from a contract | Not possible | Runs shut off in a sealed frame, after you start it |
| Page for a service such as claude.ai | The same page | On request with a looser protection, so that comments work |

## What it looks like

![What the product consists of](diagrams/container.toml)

## What you decide

| Point | What it means |
|---|---|
| Program code on the approval page | The strict rule "no script" becomes "only the named scripts". The browser refuses every other one. |
| Code from a contract | Only a prototype may bring code, and only into its frame. Prototypes without code were rejected, because they show no movement. |
| Looser protection for page services | The caller has to ask for it. The frame of a prototype stays sealed. |
| Accepted risk: a faulty prototype | It can freeze the page or show something wrong inside its frame. |
| Accepted risk: a malicious prototype | In Firefox and Safari it could contact an address and so give away what you have set. A defect of a browser could open the frame. The page holds nothing beyond the contract, and a second agent reads each program first. |
| Open questions | Three older ones on records, templates, and a licence. They do not affect this change. |

## Promises

| Promise | Kept by |
|---|---|
| The page loads nothing and sends nothing. | `STA-066`, `STA-075` |
| A prototype cannot read the page, and cannot load or send files. | `STA-075` |
| Text of a contract never runs as a program outside the frame. | `STA-068` |
| The tool still works without a network and without further programs. | `STA-001`, `STA-002` |

## The contract in prose

The standards product consists of texts and one tool. The texts are data: which rules, guides, and limits exist is
written in files, not in the program. The tool installs a release in another repository, creates the guides for
agents, checks both, and makes pages for people.

One of these pages is for the person who approves a contract. Until now it contained no program code. That is safe,
but the person can only read. Now a page may have parts to operate. Then it holds one script that belongs to the
tool and is the same on every page. The page brings a list of the allowed scripts, each identified by a fingerprint,
and the browser runs no other one.

A contract may bring a prototype, a small program that shows a behavior. The tool only passes it on and never runs it.
The browser runs it in a sealed frame: it cannot see the page or stored data, and can neither load nor send files. In some
browsers it can still contact an address; so a second agent reads each program first.

Some services show such pages and add scripts for their own functions. For them the caller can ask for a page whose
list leaves scripts to the service. The text of the contract is still written so that the browser never takes it for
a program.

Which parts exist and how they look is described in the contract for the approval page.
