# Software verification and release-engineering standard

## Purpose and relationship to branching

This standard defines the evidence required to integrate, release, and publish
projectious.work software. The
[Git branching and release standard](git-branching-and-releases.md)
defines branches, merges, and tags; this document defines what must be
proven about the exact commit and artifacts at each gate.

**VER-001** Repositories document the verification checks that apply to them. A
skipped non-applicable check is explicit (`PRF-036`); an unexpected skip in a required
gate is a failure.

**VER-002** The company has no CI: every gate in this standard runs locally
or in the development container, and its evidence comes from that run. A
repository contains no `.github/workflows/` directory and no other
project-authored CI pipeline. Repository-host settings, such as dependency
alerts or the Pages source, are not CI.

**VER-003** Repositories requiring native-host, container-engine, signing, or publication
authority also apply the
[human-controlled host-phase execution standard](human-controlled-host-phase-execution.md).

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/6554641a11fdf99fdbdf09cc0602268e3db88966); see
[README](README.md#conventions).

## Release identity and chain of custody

**VER-004** Every release defines one canonical immutable identity. It binds, as
applicable, the source revision or tree, version, release channel,
configuration, dependency locks, toolchain, declared inputs, and intended
distribution targets. Produced artifacts add their immutable digests to that
identity.

**VER-005** The project identifies the final mutable step and freezes the candidate before
human authorization, signing, attestation, or publication. Any material change
after freezing creates a new candidate identity and invalidates downstream
evidence. A check, approval, signature, or receipt is reusable only when it is
cryptographically or structurally bound to the unchanged subject it assessed.

**VER-006** Release progression is forward-only across the logical responsibilities of
candidate preparation, freezing, production, verification, authorization, and
distribution. Projects may use different state names or combine mechanically
inseparable steps, but they MUST preserve the ordering and invalidation
semantics. Missing, stale, contradictory, ambiguous, or subject-mismatched
evidence prevents advancement.

**VER-007** Producer, verifier or approver, and publisher responsibilities remain
distinguishable in policy and evidence even when one person or automation
performs more than one role. Higher-risk releases SHOULD require stronger
separation, independent verification, or distinct credentials according to a
documented threat model.

## Test layers

**VER-008** Tests are organized in these layers:

| Layer | Purpose |
|---|---|
| Unit | Prove pure behavior and edge cases quickly. |
| Component | Prove collaboration behind one boundary with controlled dependencies. |
| Black box | Prove public behavior from outside implementation internals. |
| Integration | Prove supported dependency, protocol, platform, or tool contracts. |
| Disposable end to end | Prove a complete real workflow with explicit credentials, cost, isolation, and cleanup. |

**VER-009** Higher layers are smaller than lower layers (*Testing Pyramid*).
End-to-end tests do not replace focused negative, boundary, and failure-path
tests.

**VER-010** Unit and component tests follow *TDD, Chicago School*: tests assert state and
observable results, collaborators inside the core are real, and test doubles
(named per *Test Double (Meszaros)*) replace only ports to external systems,
time, and randomness. Tests do not assert internal call sequences.

**VER-011** Default local tests MUST be deterministic, offline,
credential-free, parallel-safe, and isolated from real user state. External
integration and live tests are opt-in and declare prerequisites.

**VER-012** Logic with a large input or state space (parsers, encoders,
state machines, numeric or date logic, merge and diff algorithms) SHOULD
have property-based tests in addition to example-based tests; failing cases
found that way become permanent regression examples.

**VER-013** Distributed or concurrent protocols (replication, locking,
cross-device notification, retry and ordering guarantees) MAY be specified
and model-checked with formal methods, for example TLA+; the model lives with
the code, and its checked properties are cited in the evidence.

Feature flags are tested in both states; that rule is owned by the
[architecture standard](software-architecture-and-code-design.md) (`ARC-040`).

## Review the proof, not the diff

- **VER-014** Every change carries its verification evidence in the pull
  request: the commands run and their results, screenshots or recordings for
  user-interface changes, and diagrams where they make a structure or flow
  checkable.
- **VER-015** Reviewers check the evidence first: does it exist, does it
  cover the change and its risk, and does it belong to the exact revision.
  They read the diff to judge what the evidence cannot show. A change without
  evidence is returned unreviewed.
- **VER-016** For user-interface work, agents drive the running application
  themselves (for example through browser developer tools or a test driver),
  check the result against the specification, and attach what they observed.
  An agent that cannot run the application says so; it does not claim the
  change works.

## Verification gates

### Local fast

**VER-017** Every change passes:

- formatting and static analysis applicable to the language;
- unit and focused component tests;
- contract/schema and maintained-example validation;
- documentation checks affected by the change.

### Change-risk

**VER-018** Local-fast evidence plus checks selected from changed risk: black-box,
integration, concurrency, race, fuzz smoke, security, migration,
compatibility, performance, and platform tests.

**VER-019** Impact selection retains a mandatory core and starts from a reviewed universe
of conditional surfaces. Evidence records comparison provenance and proves a
complete partition: every surface is either selected by a deterministic
trigger or skipped with a reason. A publisher revalidates that partition.

### Release preparation (`release/*` pull request)

**VER-020** A release pull request passes:

- the complete supported test and compatibility matrix, including the
  lowest and highest supported version of every declared dependency range;
- dependency, license, vulnerability, and secret review;
- schemas, examples, generated references, and golden output;
- documentation build, links, migration, changelog, and roadmap consistency
  (`done` items match the release scope);
- clean-room or integration evidence for public extension contracts;
- builds for every supported release target.

### Candidate artifacts

**VER-021** Tests run against the exact candidate artifacts where practical, not only the
source tree. Candidate evidence records toolchain versions, skips, reruns,
platforms, and sanitized external-system evidence.

**VER-022** Readiness evidence MAY replace nested execution when nested execution would
widen the outer trust boundary without proving a release claim. Full nested
lifecycle evidence remains required when relevant inputs changed or the
release claims that boundary.

### Published release

**VER-023** Download artifacts from the publication surface and independently verify
checksums, signatures or attestations, SBOM presence, installation, version,
help, and a minimal workflow. Publication is incomplete until verification
succeeds or the release is explicitly declared failed.

**VER-024** Candidate validation, publication, and post-publication verification are
distinct lifecycle facts. A successful upload, tag, deployment command, or
HTTP response does not by itself prove that the intended release is complete.
Evidence binds the public result back to the exact approved candidate and
checks the product-specific claims made by every publication surface.

**VER-025** Distribution is idempotent and resumable where the destination permits it.
Recovery from an existing tag, release record, partially uploaded artifact,
published package, deployed site, or incomplete verification first reconciles
remote state against the approved release identity. Matching immutable work is
reused; missing steps resume; conflicting state fails closed. Recovery MUST NOT
rebuild, reapprove, or resign unchanged artifacts merely because publication
was interrupted.

## Implementation integrity

- **VER-026** Product code and production systems contain no dummy, test,
  seed, demo, sample, or placeholder data or implementations. Unfinished
  functionality is either not exposed or shows an explicit
  not-yet-implemented state that its interface contract defines, never a
  fake result. A machine interface with a closed set of
  result or error codes does not expose unfinished operations unless that set
  defines a not-implemented code.
- **VER-027** Values are computed from their live sources, not hardcoded stand-ins.
- **VER-028** Problems are never fixed by hand inside a running container. Change the code,
  image, or configuration, then rebuild the container or volume, so the fix is
  reproducible and reviewed.

Test doubles and fixtures remain legitimate inside test code.

## Regression, isolation, and reliability

- **VER-029** Every confirmed defect adds or identifies permanent regression
  coverage.
- **VER-030** A user-visible defect has a public-boundary assertion when
  feasible.
- Security defects add the permanent negative test that `SEC-025` requires.
- **VER-032** Tests use temporary roots and controlled environments.
- **VER-033** Tests do not depend on a developer home, locale, credentials, network, or
  mutable global state unless explicitly classified as integration tests.
- **VER-034** Flaky tests are defects. Quarantine is a time-boxed exception
  (`PRF-036`) and requires an owner, issue, scope, and expiry; silent retry-until-green is prohibited.
- **VER-035** Coverage is a risk signal, not a universal percentage target.
- Cache reuse never waives validation; it follows `SSC-021` and `SSC-022`.
- Structural rendering tests for security-relevant operator interfaces
  follow `HCP-027`.

## Release artifacts and provenance

**VER-038** Releases originate from clean worktrees. The annotated release
tag is created on the squash commit, and its tree MUST equal the approved
candidate tree. Repositories publish the artifacts appropriate to their
application profile plus:

- source/tag reference;
- human-curated release notes; and
- installation and verification guidance.

Checksums, SBOMs, and signatures or attestations follow the
[software supply-chain standard](software-supply-chain.md#release-supply-chain)
(`SSC-013`, `SSC-014`).

**VER-039** Build metadata (`SSC-013`) also identifies the product version and
the supported contract versions.

## Release record

**VER-040** The release record includes the release-branch commit, squash commit, tag,
approved tree, target branches, intended version,
approvals, checks, tool versions, artifacts, hashes, warnings, and
post-publication verification. Warnings requiring judgment are acknowledged
explicitly; release gates fail closed on errors.

**VER-041** The record preserves the release identity, transition evidence, distribution
destinations and receipts, and enough lineage to reconstruct what consumers
received, from which inputs, under whose authorization. Failed, skipped,
waived, or incomplete gates retain their actual outcomes and rationale rather
than being normalized into success.

**VER-042** Emergency and exceptional paths are explicit, attributable, scoped,
time-bounded, reviewable, and protected by documented compensating controls.
They do not silently weaken the normal release identity or evidence contract.

**VER-043** Repositories select assurance controls according to release risk and document
each applicable control as passed, not applicable, or covered by an exception
(`PRF-036`). A common vocabulary is encouraged; one
company-wide phase count, registry, signing product, or
implementation language is not required.

## Retired rules

- VER-031: retired in v3.0.0; see `SEC-025`
- VER-036: retired in v3.0.0; see `SSC-021`
- VER-037: retired in v3.0.0; see `HCP-027`

## Agent briefing

> Review the proof, not the diff: every change carries its evidence (commands
> and results, screenshots or recordings for UI); for UI, drive the running
> app. All gates run locally (no CI). Property-based tests for large input
> spaces; feature flags tested in both states. Select checks by application profile
> and change risk, verify exact candidate artifacts, and independently verify
> what was published.
