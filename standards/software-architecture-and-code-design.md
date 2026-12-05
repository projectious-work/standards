# Software architecture and code design standard

## Purpose and scope

This standard defines the default structure of projectious.work software:
how boundaries, modules, and code are shaped, and how architecture is
documented. It applies to applications with domain logic and external
integrations — CLIs, services, workers, and MCP servers. Libraries apply the
inner rules and leave composition to their host. Language-specific tools and
rules live in the [language guides](language-guides.md).

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/6554641a11fdf99fdbdf09cc0602268e3db88966); see
[README](README.md#conventions).

## Principles

- The core does not know its delivery mechanism or infrastructure
  (`ARC-007`, `ARC-008`).
- **ARC-002** Each architectural frame has one job; frames are not mixed into
  vague hybrids.
- **ARC-003** Module boundaries are as deliberate as service boundaries.
- **ARC-004** Architecture documentation records what a reader cannot recover
  from the code, especially decisions and their reasons.
- **ARC-005** The simplest design that meets the specification wins (*KISS
  Principle*); nothing is built for a need the specification does not state
  (*YAGNI (You Aren't Gonna Need It)*).

## Boundaries: Hexagonal Architecture

*Hexagonal Architecture* governs the system boundary:

- **ARC-006** Domain and application form the core. Public functionality
  lives there.
- **ARC-007** The core defines ports (interfaces) for everything external: CLI
  and MCP entry points, filesystems, processes, container engines, Git,
  network services, model providers, clocks, and randomness.
- **ARC-008** Adapters implement ports. Dependencies point inward only; the
  core never imports an adapter.
- **ARC-009** A composition root at the edge (the program's `main`, server
  bootstrap, or test harness) wires adapters to ports.

## Inside the core: Clean Architecture

**ARC-010** *Clean Architecture* governs the inside of the core: business
rules live in entities and use cases; frameworks, databases, transport, and
serialization are details behind interfaces.

## Modules

- **ARC-011** Cut the core along bounded contexts (*Domain-Driven Design
  according to Evans*, tactical patterns). Use one Ubiquitous Language: the
  same terms in specification, code, tests, CLI output, and documentation.
- **ARC-012** Code never crosses a bounded context: one context does not use
  another context's entities, terms, or storage. Contexts meet only at an
  explicit module API that translates between their languages.
- **ARC-013** Modules are *Deep Modules*: a small interface over substantial
  behavior. Do not split code into shallow pass-through layers.
- **ARC-014** Module boundaries follow ownership, because the structure will
  mirror the owning teams (*Conway's Law*): one owner per module. A
  repository holds one concern.
- **ARC-015** Modules are feature-centric and own their data and state. They
  communicate only through explicit module APIs and never reach into another
  module's internal types, tables, or files.
- **ARC-016** Module and package dependencies are acyclic.
- **ARC-017** Every piece of knowledge has one authoritative representation
  (*DRY (Don't Repeat Yourself)*). Code that only looks alike is not
  duplication.
- **ARC-018** Code that only looks alike is abstracted at its third
  occurrence, not before (Rule of Three). Duplicated knowledge (one fact) is
  unified at once (`ARC-017`).

## Code conventions

- **ARC-019** The repository's formatter and linter configuration is
  authoritative. Code that does not pass them is not finished. A repository
  without a linter configuration enforces the language's standard formatter
  and static checks (for example `gofmt` and `go vet`) in its verification
  scripts; adopting a linter commits its configuration and names the tool in
  the `architecture` specification, or in the `concept` specification where
  the product has no `architecture` specification.
- **ARC-020** Clean-code rules are enforced by the language's linter, not by
  prose in review comments or agent instructions. A recurring review finding
  becomes a deterministic check (`ABL-025`).
- **ARC-021** Language idioms and tools follow the
  [language guide](language-guides.md) of each language the repository
  declares, for example *Effective Go* for Go, *Effective Python* for Python,
  and the Rust API Guidelines for Rust. The repository's configuration wins
  over the idiom source where they differ.
- **ARC-022** *SOLID Principles* apply at type and module level; code aims at
  the *CUPID Properties*.
- **ARC-023** Functions keep a *Single Level of Abstraction Principle*: a use
  case reads as calls to ports and domain operations; details move into named
  functions.
- **ARC-024** The function-length limit is set in the linter configuration,
  not in prose. It is generous enough for a reasonably large function that
  reads as one step (the language guide gives the starting value); a function
  above it is split or carries a reviewed, inline lint suppression with its
  reason.
- **ARC-025** Name a recurring structure by its *GoF Design Patterns* name (an
  adapter is an Adapter). Introduce a pattern only when it removes a present
  problem.
- **ARC-026** Core operations state preconditions, postconditions, and
  invariants (*Design by Contract*); a violation inside the core is a
  programming error and fails fast. Adapters validate everything that crosses
  a trust boundary (*Defensive Programming according to McConnell*) and never
  pass unchecked input inward; input-safety rules are in the
  [application security standard](application-security.md).
- **ARC-027** An error is never swallowed. Code handles it, wraps it with
  context and propagates it, or propagates it unchanged. An empty catch block,
  a discarded error value, or a log-and-continue without a decision is a
  defect; the language guide names the lint rule that finds it.

## Code as agent input

The codebase is the main input of the agents that change it: they copy what
they see. Rules for agent instructions are in the
[agent-building standard](agent-building.md).

- **ARC-028** A construct that needs nuance to use safely is banned by a lint
  rule everywhere outside the layer that needs it. Example: React `useEffect`
  is banned in product code and allowed only inside a framework layer that
  wraps it.
- **ARC-029** Fix the root cause. Workarounds, hacks defended by comments, and
  deprecated patterns are not left in place; a deprecated pattern is migrated
  or tracked in a ticket with a lint rule that blocks new uses.

## Comments and documentation in code

- **ARC-030** Comments are written in the repository's comment language:
  `writing.surfaces.comments` in `standards.toml`, defaulting to
  `writing.language`, which defaults to English. Code identifiers follow
  `DOC-015`.
- **ARC-031** A comment explains why, not what; it is short. Code that needs a
  comment to say what it does is renamed or restructured first.
- **ARC-032** A comment is updated in the same change as the code it
  describes; a stale comment is a defect.
- **ARC-033** Commented-out code is not committed; version control keeps old
  code.
- **ARC-034** Every `TODO` and `FIXME` names its ticket, for example
  `TODO(#123): ...`; one without a ticket is not merged.
- **ARC-035** Every public element (exported function, type, constant,
  module, command) has a doc comment in the language's format, checked by the
  language's tools as the language guide names them.
- **ARC-036** Every package or module has an overview: a package doc comment,
  module docstring, or a short overview file where the language has no
  comment form.
- **ARC-037** Scripts and CLI programs explain themselves: a header comment
  states purpose and usage, and `--help` follows the
  [command-line interface standard](command-line-interface-design.md#baseline-for-every-style).

## Feature flags and debug code

- **ARC-038** In deployed services and user-interface applications, a new
  user-visible feature ships behind a release flag until it is released.
  Other profiles MAY use release flags.
- **ARC-039** Every flag is listed in a committed flag registry with these
  fields: `name`; `kind` (`release`, `operational`, or `experiment`); `owner`;
  `created` (date); `remove-by` (date, required for `release` and
  `experiment`). A flag absent from the registry is not read by code.
- **ARC-040** Tests cover the flagged behavior in both flag states.
- **ARC-041** A release flag and the code path it disables are removed after
  the feature is released, no later than its `remove-by` date.
- **ARC-042** Debug code is guarded by a flag, a build tag, or a
  preprocessor macro, and is absent or disabled in production builds.
- **ARC-043** Unfinished functionality follows the
  [implementation-integrity rules](software-verification-and-release-engineering.md#implementation-integrity)
  of the verification standard; a flag does not license a fake result.

## Testing consequences

**ARC-044** The core is tested through its ports with in-memory fakes;
adapters receive their own integration tests against the real dependency. The
test style follows the
[software verification standard](software-verification-and-release-engineering.md)
(*TDD, Chicago School*).

## Architecture documentation

- **ARC-045** The architecture contract is a frozen `architecture`
  specification as defined in the
  [specification standard](specification-layout-and-lifecycle.md#specification-kinds).
  The following structure rules apply to that specification's content.
- **ARC-046** Structure per *arc42 Architecture Documentation*. Fill only
  sections that carry information; at minimum context and scope (§3),
  building blocks (§5), crosscutting concepts (§8), architecture decisions
  (§9), and risks and technical debt (§11). Quality goals and requirements,
  where documented, use the *ISO/IEC 25010* characteristics.
- **ARC-047** Diagrams per *C4-Diagrams*: context and container views for
  every product, component views where a container's structure is not
  obvious.
- **ARC-048** Architecture decisions are recorded as *ADR according to
  Nygard* (context, decision, consequences) at `docs/adrs/NNNN-<slug>.md`,
  where `NNNN` is a four-digit sequence number that is never reused.
  Superseded decisions are marked with the superseding ADR, never deleted.
- **ARC-049** A decision about technology or technique compares the options
  with the current *SOTA (State-of-the-Art)* and dates that comparison.
- **ARC-050** Before removing a boundary, check, or rule whose purpose is
  unclear, find the reason it exists (*Chesterton's Fence*), usually in an
  ADR.

## Retired rules

- ARC-001: retired in v3.0.0; see `ARC-007`, `ARC-008`

## Agent briefing

> Ports in the core, adapters at the edge, dependencies inward (*Hexagonal
> Architecture*); *Clean Architecture* inside; *Deep Modules* per bounded
> context, never crossed. *KISS Principle*, *YAGNI*, Rule of Three; never
> swallow errors. Linter enforces style and function length; nuance-heavy
> constructs are lint-banned outside their layer; fix root causes. Comments
> say why; public elements documented; registered flags; ADRs in `docs/adrs/`.
