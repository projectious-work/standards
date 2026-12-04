# Agent-native product interfaces

## Purpose and scope

This standard defines how projectious.work products expose consequential
capabilities to AI agents without making probabilistic model behavior the
execution, authorization, or evidence boundary.

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/6554641a11fdf99fdbdf09cc0602268e3db88966); see
[README](README.md#conventions).

It applies when a product provides MCP tools or another agent-facing protocol
for mutation, deployment, reconciliation, administration, or any operation that
consumes credentials or authority or has external effects. The read-only public documentation baseline remains
governed by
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
  specific conversation state.
- **ANI-015** Native underlying tools and formats MUST remain documented
  diagnosis or recovery paths when the product delegates authority to them.
- **ANI-016** Documentation MUST describe the product as MCP-first or
  agent-native only when released agent workflows provide meaningful product
  operations beyond document retrieval.

## Capability design

**ANI-017** Tools represent bounded application use cases, not shells or
reconstructed CLI strings.

**ANI-018** The default registry is read-only. Additional capabilities are
allowlisted explicitly and absence means denial.

**ANI-019** Products SHOULD distinguish capability classes such as
inspection, planning, content mutation, deployment, administration, and
destruction when those classes have different authority or risk.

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

**ANI-051** The product roadmap MUST place agent-interface security,
documentation, and acceptance in the phase that introduces consequential MCP
tools. A read-only documentation server does not satisfy operational
agent-interface acceptance.

## Relationship to other standards

- [AI-agent accessibility and generative discovery](ai-agent-accessibility-and-generative-discovery.md)
  defines the public read-only documentation and discovery baseline.
- [Compatibility and machine interfaces](compatibility-and-machine-interfaces.md)
  governs versioned schemas and machine contracts.
- [Application output, logging, and evidence](application-output-logging-and-evidence.md)
  governs structured results, redaction, and retained evidence.
- [Application security](application-security.md) governs general security.
- [Secrets, data, and cryptography](secrets-data-and-cryptography.md#secrets-and-sensitive-data)
  governs secrets and sensitive data.
- [Software supply chain](software-supply-chain.md) governs dependencies,
  licences, and release provenance.
- [Software verification and release engineering](software-verification-and-release-engineering.md)
  governs test depth and release evidence.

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

> Keep probabilistic reasoning apart from deterministic validation, authority,
> mutation, recovery, and evidence. MCP and CLI are peer adapters over one
> *Hexagonal Architecture* core; the CLI is a full recovery path. Tools: strict
> versioned schemas, no shell, typed results, safe next actions. Language, model
> confidence, client confirmation: never identity or approval; no self-approval
> or secrets in output. Mutations idempotent or durable; partial failure reported.
