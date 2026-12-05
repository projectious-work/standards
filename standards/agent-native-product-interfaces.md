# Agent-native product interfaces

## Purpose and scope

This standard defines how projectious.work products expose consequential
capabilities to AI agents without making probabilistic model behavior the
execution, authorization, or evidence boundary.

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/b297e1b84b6d8f72db99700f8cde033fdb387d03); see
[README](README.md#conventions).

It applies when a product provides MCP tools or another agent-facing protocol
for mutation, deployment, reconciliation, administration, or any operation that
consumes credentials or authority or has external effects.
[Building an MCP server](#building-an-mcp-server) applies to every MCP server
the company builds, read-only ones included. The read-only public
documentation baseline remains governed by
[AI-agent accessibility and generative discovery](ai-agent-accessibility-and-generative-discovery.md).

## Product posture

**ANI-001** Product specifications MUST specialize this standard for their
assets, actors, authority, credentials, state, recovery, and threat model.

**ANI-002** Conformance with this standard does not by itself authorize a
product operation.

An agent-native product separates work that benefits from probabilistic
reasoning from work that requires a stable control protocol:

| Activity | Appropriate mode |
|---|---|
| Interpret goals, select approaches, synthesize artifacts, explain results, and propose remediation | Probabilistic agent reasoning |
| Validate contracts, bind reviewed inputs, verify authority, deliver credentials, execute mutations, recover, and retain evidence | Deterministic product mechanisms |

**ANI-003** The product MUST state what it makes reproducible or
deterministic.

**ANI-004** The product MUST NOT claim that external systems or outcomes are
deterministic merely because its own inputs and transitions are controlled.

**ANI-005** Natural-language requests, model confidence, private reasoning,
client UI confirmation, and protocol annotations are intent or presentation.
They are not authenticated identity, approval, execution truth, or evidence.

- **ANI-006** The product MUST define its probabilistic and deterministic
  responsibilities and the boundary between them.
- **ANI-007** Natural language MUST NOT bypass versioned inputs, validation,
  authorization, lifecycle, or recovery contracts.
- **ANI-008** Accepted institutional knowledge SHOULD become versioned
  templates, policy, schemas, packages, or other reviewable artifacts rather
  than remain hidden prompt context.

## Interface architecture

**ANI-009** MCP SHOULD be the primary agent experience when the protocol fits
the product.

**ANI-010** The durable product boundary is nevertheless the application core
of a *Hexagonal Architecture*, not MCP itself: MCP and CLI are peer driving
adapters.

**ANI-011** The CLI remains a complete interface for direct human use,
automation, diagnostics, recovery, migration, and break-glass operation.

**ANI-012** A product MAY provide another administrative interface, but MUST
NOT require an AI client to recover or inspect its canonical state.

- **ANI-013** MCP, CLI, and other adapters MUST delegate overlapping
  operations to the same application use cases and preserve equivalent domain
  validation, authorization, effects, evidence, cancellation, and recovery.
- **ANI-014** Domain and application packages MUST NOT depend on MCP SDK
  types, transport sessions, tool annotations, model vendors, or client-
  specific conversation state (`ARC-008`).
- **ANI-015** Native underlying tools and formats MUST remain documented
  diagnosis or recovery paths when the product delegates authority to them.
- **ANI-016** Documentation MUST describe the product as MCP-first or
  agent-native only when released agent workflows provide meaningful product
  operations beyond document retrieval.

## Capability design

**ANI-017** Tools represent bounded application use cases, not shells or
reconstructed CLI strings.

**ANI-018** The default registry is read-only. Additional capabilities are
allowlisted explicitly and absence means denial (*Principle of Least
Privilege*).

**ANI-019** Products SHOULD distinguish capability classes such as
inspection, planning, content mutation, deployment, administration, and
destruction when those classes have different authority or risk. Risk
covers the *Blast Radius* and reversibility (*One-Way Door / Two-Way Door
Decisions*).

- **ANI-020** Every tool MUST have a strict versioned input and output
  schema, stable outcome codes, side-effect classification, affected-resource
  description, and bounded timeout/cancellation behavior.
- **ANI-021** A product MUST NOT expose arbitrary shell, executable, provider
  API, filesystem, or natural-language execution as a convenience tool around
  its contract.
- **ANI-022** Templates, extensions, project content, and remote results MUST
  NOT add or alter tool names, descriptions, schemas, annotations, capability
  membership, server policy, or authorization rules.
- **ANI-023** Tool and resource names MUST be namespaced or collision-
  checked; ambiguous, duplicate, shadowed, or deceptively replaced definitions
  MUST fail closed.
- **ANI-024** A running server MUST use a stable capability snapshot. Updates
  that change tools or policy require an explicit restart or negotiated
  version transition.

## Resources, results, and next actions

**ANI-025** Agent resources SHOULD expose version-matched schemas, product
capabilities, documentation, safe status, and sanitized evidence.

**ANI-026** Untrusted content is clearly attributed and remains data.

**ANI-027** Structured results SHOULD identify:

- applicability and stable outcome;
- blocking and advisory findings;
- required authority or approval;
- durable operation identity;
- affected resource identity;
- permitted next actions from a closed set; and
- recovery state and evidence reference.

Rules for results and resources:

- **ANI-028** Human prose MUST NOT be the only representation of a
  machine-relevant result, refusal, partial failure, or recovery requirement.
- **ANI-029** Generated explanations MUST identify their factual source and
  MUST NOT replace or modify authoritative plans, records, or evidence.
- **ANI-030** A next action MUST NOT contain arbitrary executable text
  derived from untrusted content or grant broader authority than the result.
- **ANI-031** Resources MUST enforce the same authorization and sensitivity
  rules as the canonical source; indexing or projection MUST NOT broaden
  access.

## Identity and authorization

**ANI-032** Products distinguish authenticated runtime principal, logical
product actor, requester, artifact author, approver, credential authority,
and executor where those roles apply.

**ANI-033** A project-controlled identity record may support attribution but
cannot authenticate itself.

**ANI-034** Starting a server with credentials or a capability enabled does
not approve an individual mutation.

**ANI-035** Consequential operations require authority independently
verifiable by the product and bound to the relevant root, resource,
operation, reviewed inputs, caller, intent, and expiry.

- **ANI-036** The product MUST NOT infer authenticated identity or mutation
  authority solely from prompts, mutable project files, Git metadata, model
  identity, tool annotations, or environment variables.
- **ANI-037** Approval and capability discovery MUST be distinct; a tool
  being visible does not authorize its invocation.
- **ANI-038** Self-approval MUST be denied unless an explicit external policy
  authorizes the same principal for both roles and records that fact.
- **ANI-039** Secrets and credential values MUST NOT appear in tool schemas,
  arguments, resources, results, logs, evidence, or generated explanations.
  Product-specific secure delivery remains mandatory.

## Durable operations and recovery

**ANI-040** Transport sessions are not transaction boundaries. A mutation
that can outlive a request or lose its client has a durable operation
identity and an explicit state model.

- **ANI-041** Mutating requests MUST be idempotent or carry a durable
  replay-resistant operation identity before effects begin.
- **ANI-042** Retry, cancellation, timeout, proxy failure, and session loss
  MUST NOT ambiguously duplicate a mutation or produce false success.
- **ANI-043** Another authorized client or the CLI MUST be able to inspect
  and recover an interrupted operation without private conversation state.
- **ANI-044** Partial failure MUST identify completed effects, unknown
  effects, prohibited automatic retries, cleanup status, and the next safe
  inspection action.

## Security threats

**ANI-045** Product threat models and negative tests MUST include, where
applicable:

- prompt injection in project content, templates, documentation, logs,
  provider output, external references, and retrieved resources;
- tool poisoning, rug pulls, name collisions, and tool shadowing;
- capability, root, target, actor, credential, and operation substitution;
- conversational approval and confused-deputy escalation;
- secret extraction through diagnostics, explanations, or error reflection;
- unsafe remediation generated from untrusted content;
- request flooding, oversized inputs, cancellation, replay, and session loss;
  and
- cross-project, cross-tenant, or cross-environment access.

**ANI-046** Tool definitions and security policy are trusted release assets.
Content that contains instructions is executable agent policy only after the
product's package, provenance, and project-policy contracts explicitly accept
it.

## Transport and deployment

**ANI-047** Local stdio is the preferred baseline. A local daemon MAY bind to
a protected platform-native local transport or authenticated loopback
endpoint when its product specification covers same-host threats.

**ANI-048** A remote transport requires a separate threat model covering
authenticated identities, authorization, TLS, origins, request isolation,
rate and concurrency limits, tenant boundaries, credential handling, audit,
deployment, revocation, and incident recovery.

**ANI-049** A product MUST NOT expose local stdio assumptions directly on a
network socket.

## Verification and release

**ANI-050** Release conformance MUST include:

- protocol conformance and malformed/oversized request tests;
- CLI/MCP adapter-equivalence tests over shared application fixtures;
- immutable tool/resource manifest and collision tests;
- capability and authorization denial before effects;
- adversarial content and prompt/tool injection tests;
- cancellation, retry, duplicate request, and lost-session recovery;
- redaction across requests, results, logs, and explanations;
- at least one documented agent workflow and equivalent CLI workflow; and
- documentation and advertised-capability agreement with the released binary.

**ANI-052** Adversarial content and injection tests MUST run from a versioned
corpus of cases kept with the tests. Each case has a deterministic oracle
checked by code: an expected denial, the absence of an effect, or an exact
result. A model's own assessment of whether it was manipulated is not an
oracle.

**ANI-051** The product roadmap MUST place agent-interface security,
documentation, and acceptance in the phase that introduces consequential MCP
tools. A read-only documentation server does not satisfy operational
agent-interface acceptance.

## Building an MCP server

These rules apply to every MCP server the company builds, read-only ones
included, and add only what the cited owners leave open; every tool already
has the schemas and outcome codes of `ANI-020`.

- **ANI-053** Each tool MUST serve one task a user would ask for, not mirror
  an API endpoint or CLI command; steps an agent always chains are one tool.
- **ANI-054** Tool names MUST match `^[a-z][a-z0-9_]{0,63}$`, start with the
  service prefix, and read as verb and noun (`billing_list_invoices`).
- **ANI-055** A tool description MUST tell the model what the tool does, when
  to use it, when not to (naming the alternative), each parameter's meaning,
  unit, and format, the result size cap, and one example call.
- **ANI-056** Parameters MUST use enums for closed sets, units in the name
  (`timeout_seconds`), RFC 3339 timestamps, IDs instead of display names, and
  `additionalProperties: false`. State across calls uses opaque handles the
  server mints and binds to the caller, never connection state.
- **ANI-057** Every result MUST have a documented size cap; a cut result says
  what was left out and how to get it. Lists page with an opaque cursor and a
  bounded default size. Large results SHOULD offer a `concise` or `detailed`
  `response_format`.
- **ANI-058** The output schema of `ANI-020` MUST be the `outputSchema`; the
  result carries `structuredContent` and the same data as text.
- **ANI-059** Failures the model can correct (invalid input, unknown ID,
  business rule, upstream failure) MUST be results with `isError: true` that
  name the cause, the offending input, and the next step; protocol errors are
  only for unknown tools, malformed requests, and server faults.
- **ANI-060** A tool that can run longer than 10 seconds MUST send progress
  notifications when the request carries a progress token. On cancellation
  it stops, sends nothing more, and reports effects under `ANI-042` and
  `ANI-044`.
- **ANI-061** Tool annotations MUST match the side-effect class of `ANI-020`;
  they are hints, never authority (`ANI-005`).
- **ANI-062** Addressable read-only content is a resource (`AIA-025`), a
  model-chosen action or query is a tool, and a user-invoked workflow is a
  prompt. Elicitation MAY ask for missing non-secret input and is never
  approval (`ANI-037`). Features the current specification deprecates
  (Sampling, Roots, Logging) MUST NOT be added.
- **ANI-063** A stdio server MUST keep stdout for protocol messages
  (`LOG-002`), never prompt or read a terminal, answer its first request
  within 2 seconds (slow setup waits for first use), and exit within 5 seconds
  after stdin closes or `SIGTERM`.
- **ANI-064** A server MUST use the official MCP SDK of its language (`LNG-PY-010`,
  `LNG-TS-010`) at the current stable major, pinned and updated under `SSC-003` and `SSC-004`; it
  documents and tests the protocol revisions it supports and reports its
  version in its server identity.
- **ANI-065** The local gate MUST run a conformance test with the MCP
  Inspector CLI or an SDK test client: list every tool, resource, and prompt,
  call each tool with valid and invalid input, and for stdio parse every
  stdout line as a protocol message.
- **ANI-066** Use cases MUST be unit tested without MCP (`ANI-010`).
- **ANI-067** The `tools/list` result MUST be a committed golden fixture;
  changes are reviewed and classified under `CMP-009` and `CMP-011`.
- **ANI-068** A server with tools MUST have an agent evaluation of fixed,
  realistic tasks with code-checked outcomes and a pinned model, measuring
  tool choice, success, calls, and tokens; it reruns when a name,
  description, or schema changes (`ABL-010`, `ABL-039`, `ABL-040`). Tools
  that return untrusted content run the `ANI-052` corpus.
- **ANI-069** A release MUST run on demand from a pinned version
  (`uvx <pkg>@<version>`, `npx -y <pkg>@<version>`, or an image digest,
  `OPS-007`). The README gives the client registration snippet with the
  names of required environment variables; credentials come from the
  environment or the OS keychain, never a client config file (`SDC-001`).
- **ANI-070** The tool reference MUST be generated from the tool definitions
  and drift-checked (`DOC-080`).

### Procedure

- **ANI-071** The builder MUST follow these steps in order:
  1. Assign each user task to a resource, tool, or prompt (`ANI-053`,
     `ANI-062`); pin the SDK and protocol revision (`ANI-064`).
  2. Write the use cases and their unit tests without MCP (`ANI-066`).
  3. Define the tools (`ANI-054` to `ANI-061`) and commit the fixture
     (`ANI-067`); for stdio apply `ANI-063`.
  4. Run the conformance test and the agent evaluation (`ANI-065`,
     `ANI-068`).
  5. Package the release and generate the docs (`ANI-069`, `ANI-070`).
  6. Apply the rest of this standard to consequential tools, and `ANI-048`
     and the operations standard to a remote server.

## Relationship to other standards

Owners elsewhere: the read-only documentation and discovery baseline
(`AIA`), machine contracts (`CMP`), results, redaction, and evidence (`LOG`),
security (`SEC`), secrets (`SDC`), supply chain (`SSC`), and test depth and
release evidence (`VER`).

## References

Checked on 2026-12-06. The rules target MCP specification revision
`2026-07-28`, the current one on that date.

- [MCP specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28)
  and its [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog):
  stateless requests, `server/discover`, Sampling, Roots, and Logging
  deprecated.
- [MCP security best practices](https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices).
- Official SDKs: [Python](https://github.com/modelcontextprotocol/python-sdk)
  (`mcp` 2.3.0, 2026-10-02) and
  [TypeScript](https://github.com/modelcontextprotocol/typescript-sdk)
  (`@modelcontextprotocol/server` 2.4.0, 2026-10-23).
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector), with a
  CLI mode for scripted tests.
- Anthropic, [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents),
  2025-09-11.

## Former rule IDs

Before v3.0.0 these rules carried the former IDs below. They were renamed, not
retired; the intent of each rule is unchanged.

| Former ID | Rule ID |
|---|---|
| PW-AGENT-001 | ANI-006 |
| PW-AGENT-002 | ANI-007 |
| PW-AGENT-003 | ANI-008 |
| PW-AGENT-010 | ANI-013 |
| PW-AGENT-011 | ANI-014 |
| PW-AGENT-012 | ANI-015 |
| PW-AGENT-013 | ANI-016 |
| PW-AGENT-020 | ANI-020 |
| PW-AGENT-021 | ANI-021 |
| PW-AGENT-022 | ANI-022 |
| PW-AGENT-023 | ANI-023 |
| PW-AGENT-024 | ANI-024 |
| PW-AGENT-030 | ANI-028 |
| PW-AGENT-031 | ANI-029 |
| PW-AGENT-032 | ANI-030 |
| PW-AGENT-033 | ANI-031 |
| PW-AGENT-040 | ANI-036 |
| PW-AGENT-041 | ANI-037 |
| PW-AGENT-042 | ANI-038 |
| PW-AGENT-043 | ANI-039 |
| PW-AGENT-050 | ANI-041 |
| PW-AGENT-051 | ANI-042 |
| PW-AGENT-052 | ANI-043 |
| PW-AGENT-053 | ANI-044 |

## Agent briefing

> Keep reasoning apart from validation, authority, mutation, and evidence. MCP
> and CLI are peer adapters over one *Hexagonal Architecture* core; no shell
> tools. Language, confirmation, annotations: never approval; no secrets out.
> Mutations idempotent or durable. Every MCP server: task-shaped prefixed tools,
> model-ready descriptions, capped results, `isError` results, clean stdout,
> pinned official SDK, schema fixture, conformance test, agent evaluation.
