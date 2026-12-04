# Agent execution budget standard

## Purpose and scope

This standard limits how AI agents spend parallelism, review rounds,
verification runs, and waiting time. It applies to every projectious.work repository and to every
harness that dispatches sub-agents or drives verification loops.

The
[spec-driven development cycle](spec-driven-development-cycle.md) decides
which work may run in parallel; this standard caps how much runs at once
and how long loops may continue.

## Principles

- **BUD-001** Parallelism is a tool, not a goal. Uncapped fan-out exhausts
  usage limits before it produces results.
- **BUD-002** The primary agent keeps the core work: concept, core
  implementation, integration, and review of delegated results. Sub-agents
  lack the full conversation context.
- **BUD-003** Every loop has an exit: a round limit, a rerun limit, or an
  escalation.
- **BUD-004** Waiting is not work.

## Concurrency

- **BUD-005** At most **3 sub-agents** run concurrently, including short
  tasks.
- **BUD-006** Work exceeding that capacity runs in waves: a new sub-agent
  starts only after a running one has finished. Bundle related tasks instead
  of splitting them.
- **BUD-007** Delegate only bounded side tasks with a precise brief: broad
  search, research, inventory, narrowly scoped follow-ups, or a planned
  parallel work package from an approved plan.

## Review and verification loops

- **BUD-008** An external or independent review gate runs at most **2
  rounds**, or fewer where `agents.review_rounds` in `standards.toml` sets
  it. After that, the primary agent decides open points against the
  baseline, records the decisions with rationale, and does not renegotiate
  rejected findings. Decisions that another standard reserves for a person
  (an `accepted` disposition under `SEC-023`, a risky change under
  `GIT-058`) go to that person.
- **BUD-009** Low-severity findings become owned follow-up work, not merge
  blockers.
- **BUD-010** Fixes from one review round are applied and pushed as one
  batch, never one push per finding.
- **BUD-011** Get the affected suites green locally before pushing. Heavy
  suites (full browser acceptance, native contract suites, image builds) run
  once at the ready-for-merge gate or on the phase branch — not on every
  push.

## Failures and waiting

- **BUD-012** A failed verification run or required check gets at most **1
  rerun**. A second failure is a defect to analyse.
- **BUD-013** A verification run or required check that fails only because
  of infrastructure or settings (also failing on the base branch or in
  unrelated changes) is reported once to the owner, with evidence, instead of
  waiting or retrying.
- **BUD-014** Do not poll. End the turn and resume on a completion or failure
  signal, or after a single long delay of at least 30 minutes.

## Agent briefing

> At most 3 sub-agents at once, in waves; keep core work yourself. Review
> gates get at most 2 rounds (`agents.review_rounds`), failed verifications 1
> rerun, infrastructure failures one evidenced report to the owner. Push
> batches, not findings. Never poll.
