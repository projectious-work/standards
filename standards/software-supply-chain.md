# Software supply chain standard

## Purpose and scope

This standard defines how projectious.work software selects, records,
updates, and licenses its dependencies, how releases prove what they contain,
and how known vulnerabilities are handled and by when. It applies to every
repository that has dependencies, vendored content, or published outputs.

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/6554641a11fdf99fdbdf09cc0602268e3db88966); see
[README](README.md#conventions).

The company has no CI. Every check here runs as a local verification gate as
defined by the
[verification and release-engineering standard](software-verification-and-release-engineering.md#verification-gates),
or as a setting of the repository host. Severity names follow the
[application security scale](application-security.md#security-review-of-a-change)
(`SEC-022`).

## Dependency policy

- **SSC-001** Every direct dependency MUST have a documented purpose.
- **SSC-002** Selection and upgrade review MUST consider maintenance,
  licence, provenance, transitive weight, vulnerabilities, platform support,
  and whether a standard-library or small local solution is clearer.
- **SSC-003** Dependencies MUST be declared and pinned, and lockfiles MUST
  be committed where the ecosystem supports them.
- **SSC-004** Dependency updates MUST include the relevant tests, advisory
  review, and changelog or migration review. An upgrade is merged only when
  the tests pass on the upgraded versions.
- **SSC-005** Supported dependency versions MUST be tested.
- **SSC-006** Vendored source, fonts, media, binaries, and generated bundles
  MUST retain their licence, required notices, and provenance.

## Licences

- **SSC-007** Every dependency and vendored item MUST have a licence that
  fits this table, identified by its SPDX identifier where one exists:

  | ID | Category | Examples | Use |
  |---|---|---|---|
  | **SSC-008** | Permissive | MIT, BSD-2-Clause, BSD-3-Clause, Apache-2.0, ISC, Zlib, 0BSD, BSL-1.0, PSF-2.0, CC0-1.0; for fonts and media also OFL-1.1 and CC-BY-4.0 | Allowed, with the required notices. |
  | **SSC-009** | Weak copyleft | LGPL-2.1, LGPL-3.0, MPL-2.0, EPL-2.0 | Allowed after a recorded review of how the component is linked, modified, and distributed. |
  | **SSC-010** | Strong or network copyleft, source-available | GPL-2.0, GPL-3.0, AGPL-3.0, and licences that restrict field of use | Only with recorded owner approval. |
  | **SSC-011** | Unknown or none | No licence, unclear licence, or a licence not listed here | Forbidden until classified into a row above. |

- **SSC-012** A licence scan against this table MUST run as part of release
  preparation and whenever dependencies change. Findings in a review or
  forbidden row block the change until resolved.

## Release supply chain

- **SSC-013** Applicable release profiles MUST include:
  - vulnerability analysis of reachable code and dependency manifests;
  - static security analysis appropriate to the language;
  - licence and provenance review;
  - SBOM generation;
  - scanning of built artifacts, not only source;
  - checksums and signatures or attestations;
  - build metadata identifying the source commit and toolchain; and
  - independent post-publication verification.
- **SSC-014** Every published output MUST ship an SBOM: packages, images,
  binaries, and archives.
- **SSC-015** Signing identities, publishing credentials, trust roots, and
  trusted caches MUST be scoped to the minimum release stage, subject,
  destination, and lifetime that require them.
- **SSC-016** Production credentials MUST NOT be exposed to candidate
  preparation or credential-free validation.
- **SSC-017** Authorization evidence MUST identify the exact immutable
  subject and intended distribution target; it cannot be replayed for a
  changed candidate or a broader destination.
- **SSC-018** Vulnerability evidence MUST preserve the complete raw scanner
  output and a normalized disposition.
- **SSC-019** Fix-available findings at the configured blocking severity
  MUST fail the gate. No-fix findings at that severity become explicit
  publication-required warnings rather than being silently ignored or making
  release permanently impossible.
- **SSC-020** Scanner failure and reviewed exceptions MUST be reported as
  distinct outcomes.
- **SSC-021** Content-addressed caches MAY be reused only when their
  identity binds the candidate or source and the relevant toolchain inputs,
  and no validation command is skipped. The selected cache policy is
  evidenced and a force-fresh mode is available.
- **SSC-022** Downloaded package and build caches MUST remain outside
  repository scanner roots or use an explicit reviewed exclusion.
- **SSC-023** External runtime prerequisites MUST be inventoried separately
  from packaged dependencies.
- **SSC-024** A source-provided container definition MUST NOT be presented
  as a published or supported container image unless the project publishes
  and supports one.

## Vulnerability handling and fix deadlines

- **SSC-025** Dependency alerts and automated security updates MUST be
  switched on in the repository host settings. These are host settings, not
  CI workflows.
- **SSC-026** Static security analysis appropriate to the language MUST run
  on every pull request as part of the local change-risk verification gate,
  and its result is recorded in the pull request.
- **SSC-027** Maintainers MUST follow the security advisories of the
  languages, frameworks, runtimes, and base images in their stack.
- **SSC-028** A known vulnerability in released or deployed code MUST be
  fixed, or mitigated with a recorded `accepted` disposition (`SEC-023`),
  within these deadlines from the day it becomes known:

  | Severity | Deadline |
  |---|---|
  | critical | 7 days |
  | high | 30 days |
  | medium | 90 days |
  | low | 180 days or the next planned release, whichever is earlier |

- **SSC-029** Repositories MAY tighten these deadlines and MUST NOT loosen
  them.

## Agent briefing

> Every direct dependency has a purpose; pin it, commit the lockfile, and
> test upgrades. Vendored code keeps its licence; check every licence against
> the table. Dependency alerts and security updates are on in the repository
> host; static security analysis runs locally on every pull request; no CI.
> Ship an SBOM, checksums, and signatures for every published output, and
> verify the published artifact. Fix vulnerabilities within the deadlines.
