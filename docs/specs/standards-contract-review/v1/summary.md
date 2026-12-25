# Contracts that a person can read and approve quickly

## In short

You approve every specification. Today the important points are spread over
technical files. In future each specification starts with a summary in plain words, and
each request for approval brings a page that shows it first.

## What changes

- **Summary:** today there is none. In future it is a required part of each new version.
- **Test descriptions, risks, open points, and more:** today every author decides. In future eleven sections are
  fixed, and each requirement says how it is tested.
- **Diagrams and screen designs:** today optional. In future each version shows those that fit, or says why
  not.
- **Review:** today an agent describes the change in its own words. In future you get a page made from the
  specification itself, with old and new text side by side.

![One page from top to bottom: title with figures for changes, risks, open points, and proofs, and the links to the parts at the side. Then the management summary with subject, change, the most important screens, approval, and promises, then the risks. Below: review findings, prose, diagrams, differences, tests, and the full contract.](design/a-one-page.svg)

![The author writes a draft with summary and views and commits it. If check-specs reports errors, the author repairs them. A reviewer who is not the author compares summary and contract; findings lead back to the author. Then the agent makes the page and asks a person. If the person wants changes, the draft changes and a new page follows. If the person approves, the version is frozen.](diagrams/flow.svg)

## To approve

- The new required parts apply to every project that uses the standards, for new versions only. Existing
  versions stay valid.
- Each specification takes more work: a summary, fixed sections, and drawn diagrams.
- Agents may put the page on a private page service, if your data rules allow it.
- One long page; tabs and a step-by-step view were rejected.
- The release is a major version, because projects must act on the new rules.
- Accepted risk: the tool cannot see whether a summary is true. A reviewer checks.

## Promises

- You learn what a contract is about, what changes, and what you approve before any technical detail.
  (`STV-001`, `STV-002`, `STV-021`)
- A missing diagram, screen, or section is a stated decision, never an oversight. (`STV-006`, `STV-009`,
  `STV-039`)
- Each requirement names how it is proven. (`STV-042`)
- The summary itself shows the most important screens and diagrams. (`STV-010`, `STV-021`)
- The page shows differences that the tool found itself, not only those the author mentions. (`STV-023`)
- Your approval belongs to exactly the text you saw. If it changes, you are asked again. (`STV-020`,
  `STV-015`)
- The page works offline, loads nothing, and runs no program code. (`STV-029`, `STV-030`)

## The contract in prose

A specification is the contract between the person who orders something and the people and agents who build
it. It has to be precise, and that makes it hard to read. This feature adds a readable layer on top and
leaves the precise part as it is. Where the two disagree, the precise requirements win and the summary is
corrected.

The readable layer is one new file, `summary.md`. It has five sections in a fixed order: the subject, the
changes, the points to approve, the promises, and the whole contract told as a text. The first four fit on
one screen page. Each promise names the requirements that keep it, so a reviewer can check that it is not
just advertising.

Below it, some sections become fixed: goal, scope, success criteria, assumptions, decisions, risks, open points,
and the way back, further quality, security, and a table that names for each requirement how it is tested. They
come from established templates. A section that does not apply says why in one sentence.

Each version also lists its views, that is its diagrams and screen designs. A table says which views each
kind of specification needs. An architecture shows for example its surroundings, its building blocks, a main
flow, and its network. A feature shows its flow and, if people see it, its screens. A view that does not
apply is listed too, with the reason. The check of the specifications reports what is missing before anyone
is asked to approve.

A new command, `spec-page`, turns one or more versions into a single HTML page. If a change touches concept,
architecture, and feature, you read one page and not three. The summaries come first. Then come the risks
and open points, the findings of the review, the prose, the diagrams, a comparison with the previous version, the tests, and at
the end the full contract. A project that works in another language than the reader can hand in a translation of the
summary; the page marks it as a translation.

Before you see the page, a reviewer who did not write the specification compares the summary with the
contract. For a small change that you asked for yourself, the author does this. A cost, a risk, or a breaking change that is missing from the summary is a finding. The page carries
a fingerprint of the content, a long number that changes with every letter. You approve in your own words, the
agent records the fingerprint, and after the freeze anyone can compare it.
