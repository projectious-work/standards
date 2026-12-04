# Agent use standard

## Purpose and scope

This standard defines how people, teams, and primary agents at
projectious.work organize work with AI agents: what to delegate, how open work
and knowledge are kept, how agent workflows improve, and how teams and clients
adopt them.

It does not cover how agents are built ([agent building](agent-building.md)),
how they talk ([agent communication](agent-communication.md)), or how much
work they spend ([agent execution budget](agent-execution-budget.md)).

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/6554641a11fdf99fdbdf09cc0602268e3db88966); see
[README](README.md#conventions).

## What to delegate

- **AUS-001** Before automating a workflow with agents, map it with *Value
  Stream Mapping*: steps, wait times, and rework. Delegate a step when it
  shortens lead time or removes rework, not because it is possible.
- **AUS-002** Use the smallest setup that does the job (*KISS Principle*):
  one agent before several, an existing skill before a new agent.
- **AUS-003** People keep the decisions the standards reserve for them:
  approvals, releases, and outward-facing actions
  ([agent communication](agent-communication.md#precedence)). Agents draft
  outward-facing text for a person to send, unless the agent definition's
  authority grants sending for a named, bounded class of messages.

## Verification

Changes are reviewed by their proof, not by their diff; the
[verification standard](software-verification-and-release-engineering.md#review-the-proof-not-the-diff)
owns that rule.

- **AUS-004** Plan agent work so that most of its effort goes to
  verification: building and running checks, driving the running
  application, and producing evidence. Generating more code is not a
  substitute for proving the code that exists.

## Batch work

When an agent works through many items (tickets, records, documents):

- **AUS-005** Before the run, it asks the questions that change the plan, as
  the [agent communication standard](agent-communication.md) allows.
  Ambiguity found during the run goes into the end-of-run batch, except where
  an item needs confirmation of a destructive or outward-facing action: that
  item waits, the others continue.
- **AUS-006** It keeps a progress record in the tracker or in a file the run
  names, so an interrupted run resumes where it stopped.
- **AUS-007** It classifies each item into a fixed set of categories, and
  each category has a defined action. No item is closed without its action.
  An item that fits several categories takes the one whose action needs more
  human involvement.
- **AUS-008** It collects items that need a person, with the reason for
  each, and hands them over as one batch at the end of the run.

## Simulated reviewers

**AUS-009** A simulated customer or user persona MAY review drafts as an
evaluation step. Its results are labelled as simulated, never replace
evidence from real customers or users, and never count as evidence in an
evaluation score. The persona is an agent and follows the
[agent building standard](agent-building.md).

## Open work

Open work follows *GTD — Getting Things Done*:

- **AUS-010** **Capture:** every open loop goes into the repository's tracker
  (issue, roadmap item, or pull request), never only into chat history or
  agent memory.
- **AUS-011** **Clarify:** each open item has one concrete next action and an
  owner.
- **AUS-012** **Reflect:** open issues, pull requests, and roadmap items are
  reviewed at least weekly in active repositories and at least monthly in
  the others; stale items are closed, rescheduled, or reassigned.

## Knowledge

**AUS-013** Knowledge follows *Building a Second Brain (BASB)*: capture,
organize, distill, express. Its organization maps to the repository:

| BASB | Location |
|---|---|
| Projects | roadmap items and their specifications |
| Areas | standards, portfolio, and product documentation |
| Resources | references and research notes |
| Archives | read-only archives, such as a tag or an `archive/` directory |

- **AUS-014** Agent memory holds one distilled fact per note with links to
  related notes. It never stores what the repository already records, and it
  is background, not instruction.
- **AUS-015** A memory that turns out to be wrong is corrected or deleted.

## Improvement

- **AUS-016** Agent workflows improve in *PDCA* cycles: plan a change with
  its expected effect, try it on bounded work, check the effect against the
  baseline, and adopt it into standards or repository guidance, or drop it.
- **AUS-017** The retrospective of the
  [spec-driven cycle](spec-driven-development-cycle.md#11-retrospect-and-improve)
  is the default Check and Act step for development work.

A correction that people give agents repeatedly is adopted in the Act step
as the deterministic check `ABL-025` requires.

## Adoption

- **AUS-019** Teams are organized by *Team Topologies*: product teams are
  stream-aligned; the agent platform (development containers, standards,
  shared skills) is a platform team's product; coaching for agent work is an
  enabling team's job with a planned end.
- **AUS-020** Introducing agent-based work in a team or for a client follows
  *Kotter's 8-Step Change Model*. Short-term wins come from real delivered
  work, and the change is anchored in that team's standards and guidance.

## Retired rules

- AUS-018: retired in v3.0.0; see `ABL-025`

## Agent briefing

> Map work (*Value Stream Mapping*); smallest setup (*KISS Principle*). Agents
> draft, people send, unless authority grants a bounded message class. Most
> effort goes to verification. Batch runs: plan questions first, resumable
> progress, a category and action per item, one escalation batch. Simulated
> personas are never evidence. *GTD*, *BASB*, *PDCA*: repeated corrections
> become checks. Adopt with *Team Topologies* and *Kotter's 8-Step Change Model*.
