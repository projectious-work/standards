# Git branching and release standard

## Purpose and scope

This is the branching standard for every projectious.work repository. It
defines how humans and AI agents develop, specify, release, and maintain
software.

The model is *GitHub Flow* with *Conventional Commits*: every change is made
on a short-lived branch from `main` and squash-merged back into `main`. The
company deviates from canonical *GitHub Flow* in four places only:

1. releases are cut on short-lived `release/*` branches (see
   [Releases and tags](#releases-and-tags));
2. specifications are written and frozen on `spec/*` branches before
   development (see [Specifications](#specifications));
3. supported older versions live on long-term-support branches `lts/*` (see
   [Long-term support](#long-term-support));
4. a spec-driven phase with separate acceptance-test and implementation tracks
   integrates them on a phase branch before it reaches `main` (see
   [Specifications](#specifications)).

**GIT-001** This is the single company flow; repositories do not select
another branching strategy. Besides `main`, only `lts/*` lines are
long-lived; there are no development, pre-release, or release lines.

The linked
[software verification and release-engineering standard](software-verification-and-release-engineering.md)
governs the evidence, tests, artifacts, and post-publication checks required
before a merge or a tag.

Terms in *italics* are [Semantic Anchors](https://github.com/llm-coding/Semantic-Anchors/tree/6554641a11fdf99fdbdf09cc0602268e3db88966); see
[README](README.md#conventions).

## Branches

| ID | Branch | Purpose | Lifetime | Merges into |
|---|---|---|---|---|
| **GIT-002** | `main` | Integrated, releasable history. | permanent | — |
| **GIT-003** | `feat/<name>` | A feature. | short | `main` or its `lts/*` line |
| **GIT-004** | `fix/<name>` | A bug fix, including a hotfix. | short | `main` or its `lts/*` line |
| **GIT-005** | `chore/<name>` | Everything else: refactoring, docs, tests, build, toolchain, dependencies. | short | `main` or its `lts/*` line |
| **GIT-006** | `spec/<name>-v<N>` | Drafting version N of a specification. | short | `main` |
| **GIT-007** | `<prefix>/<name>-tests`, `-impl` | Tracks of a spec-driven phase. | short | their phase branch `<prefix>/<name>` |
| **GIT-008** | `release/vX.Y.Z` | Preparing one release; no development. | short | `main` or its `lts/*` line |
| **GIT-009** | `lts/vN` | A supported older major (or `lts/vN.M` for a minor line). | until end of support | never merged |

**GIT-010** `gh-pages` and other generated publishing branches are outside
this model: they are written only by their documented build command and never
developed on.

### Branch names

```text
<prefix>/[<issue>-]<slug>
```

- **GIT-011** `<slug>`: lowercase kebab-case, `[a-z0-9-]`, no further `/`.
- **GIT-012** Everything after `<prefix>/` (LTS token, ticket number, slug,
  and suffixes such as `-v2` or `-tests`) is at most 40 characters.
- **GIT-013** `<issue>-`: the tracking ticket number, when the repository
  tracks tickets.
- **GIT-014** Work for an LTS line starts the name with `lts<N>-` (for
  `lts/vN`) or `lts<N>.<M>-` (for `lts/vN.M`; the only place a `.` is
  allowed), so the merge target is visible.
- **GIT-015** `spec/[<issue>-]<slug>-v<N>` develops version N of a
  specification (the first is `-v1`); its directory and tag are defined by
  the [layout standard](specification-layout-and-lifecycle.md#names).
- **GIT-016** `release/` names carry the exact version with `v`, including
  prereleases.

```text
feat/123-oauth-login
fix/null-crash-on-empty-config
chore/bump-go-1-24
spec/payments-api-v1
spec/123-payments-api-v2
release/v1.4.0
release/v2.0.0-rc.1
lts/v1
fix/lts1-123-null-crash        → PR into lts/v1
release/v1.4.1                 → cut from lts/v1
```

### Commit messages

**GIT-017** Commit messages and squash-merge titles follow *Conventional
Commits*: a type, an optional scope, and an imperative subject; `!` or a
`BREAKING CHANGE:` footer marks a breaking change. Types map to *Keep a
Changelog* sections and to the *Semantic Versioning (SemVer)* bump. Required
attribution trailers follow the repository's policy.

**GIT-018** Layout follows the *50/72 Rule*, with one deviation: a
squash-merge title MAY exceed 50 characters for type, scope, and
pull-request number, but never 72.

**GIT-019** Subject and body are written in the language of
`writing.surfaces.commits` in `standards.toml` (default: `writing.language`,
see the
[documentation standard](open-source-documentation-strategy.md#writing-language));
pull-request titles and descriptions use `writing.surfaces.pull_requests`.
Conventional Commit types, scopes, and footer tokens such as
`BREAKING CHANGE:` and `Spec:` stay English; code identifiers follow
`DOC-015`.

**GIT-020** The squash-merge title MUST be a valid Conventional Commit whose
type matches the branch prefix:

| Branch prefix | Allowed squash-title types |
|---|---|
| `feat/` | `feat` |
| `fix/` | `fix`; `perf` when it corrects a regression; `revert` when it undoes a regression |
| `chore/` | `docs`, `refactor`, `test`, `build`, `style`, `perf`, `chore`, `revert` |
| `spec/` | `docs(spec)` |
| `release/` | `chore(release): vX.Y.Z`, the only commit |

**GIT-021** A breaking change keeps its branch prefix and carries `!` in the
squash title.

## Normal flow

**GIT-022** Every change follows these steps:

1. Fetch, then create the branch from the current tip of its target (`main`,
   or the `lts/*` line).
2. Keep it focused and short-lived; rebase on or merge the target when it
   drifts.
3. Run the repository's documented verification on the branch head and put
   the result in the pull request.
4. Obtain approval as the repository's approval mode requires (see
   [Approval and merge authority](#approval-and-merge-authority)), then
   squash-merge.
5. Delete the branch.

**GIT-023** Documentation, tests, schemas, migrations, and release metadata
follow the same path as code.

**GIT-024** AI agents MUST determine the target branch before creating a
branch or pull request; an unclear target is a stop condition.

### Keeping `main` green

**GIT-025** Verification runs locally or in the development container
(`VER-002`). After every merge the author verifies the merge commit on the
target branch.

**GIT-026** A red `main` or `lts/*` branch is fixed forward immediately,
before new work builds on it.

**GIT-027** Acceptance tests written ahead of their implementation merge
together with the implementation that makes them pass; `main` never carries
an intentionally failing test.

## Workflows

- **GIT-028** **Feature.** If the change affects the product concept or
  architecture, first freeze the next `concept` or `architecture` version;
  then freeze the feature's specification version (each on its own `spec/`
  branch, see the
  [layout standard](specification-layout-and-lifecycle.md#specification-kinds));
  then implement on `feat/`, citing `Spec: <slug>@v<N>`, following the
  [spec-driven cycle](spec-driven-development-cycle.md).
- **GIT-029** **Fix.** A short `fix/` branch that cites the specification
  version stating the correct behavior (`Spec: <slug>@v<N>`). If that version
  is wrong or silent about the case, its next version freezes first.
- **GIT-030** **Hotfix.** When production is broken, a `fix/` branch MAY land
  without a new specification version. Its pull request cites the
  specification version it restores (`Spec: <slug>@v<N>`) or opens a
  specification-gap ticket and cites it (`Spec-gap: <ticket>`). The
  follow-up, a specification version that states the corrected behavior or
  the ticket closed with the reason none is needed, is done before the next
  release of that line that is not itself a hotfix release.
- **GIT-031** **Cleanups.** Clean-ups of code the change touches anyway
  follow the [refactoring standard](refactoring.md) (`REF-010`, `REF-011`);
  their commits on the branch are typed `refactor` or `style`.

## Specifications

Specifications are written before development, following the
[spec-driven development cycle](spec-driven-development-cycle.md).

1. **GIT-032** Specification versions follow the
   [layout lifecycle](specification-layout-and-lifecycle.md#lifecycle):
   branch `spec/[<issue>-]<slug>-v<N>`, freeze, squash merge, tag
   `spec/<slug>/v<N>` on the squash commit. Frozen versions never change.
2. **GIT-033** Implementation branches never change `docs/specs/`, except the
   one-time migration of `SPL-045`. Their pull requests carry one
   `Spec: <slug>@v<N>` line per specification they implement (none for pure
   chores).
3. **GIT-034** A phase with separate acceptance-test and implementation
   tracks keeps them on `<prefix>/<slug>-tests` and `<prefix>/<slug>-impl`,
   where `<slug>` names the phase (its roadmap item), not a specification.
   The integration owner merges them (plain merge, no squash) into the phase
   branch `<prefix>/<slug>`, which squash-merges into `main` once every
   acceptance test passes. Track branches are the only branches that do not
   target `main` or an `lts/*` line; the information barrier of the
   [spec-driven cycle](spec-driven-development-cycle.md) applies to them.

## Releases and tags

**GIT-035** A release branch contains no development. It holds exactly one
commit, `chore(release): vX.Y.Z`, which updates the changelog (its entry is
the curated release notes) and the version metadata. Roadmap statuses change
afterwards (see the
[roadmap standard](product-roadmap-and-development-evidence.md)).

**GIT-036** A release follows these steps:

1. Create `release/vX.Y.Z` from the tip of `main`, or of the `lts/*` line for
   an LTS release.
2. Make the release commit and run the release gates of the
   [verification and release-engineering standard](software-verification-and-release-engineering.md).
3. After approval by a person, squash-merge the release branch.
4. Tag the squash commit on `main` (or `lts/*`) with `vX.Y.Z`, then publish.
5. Delete the release branch.

**GIT-037** If the release finds a defect, close the release pull request,
fix the defect through `fix/*`, and cut a new release branch. Never fix on a
release branch.

**GIT-038** A version number is reused only if nothing was tagged or
published with it.

**GIT-039** Release tags MUST be annotated and SHOULD be cryptographically
signed. A published tag MUST never be moved or reused; a mistake is repaired
by a new version.

**GIT-040** Release artifacts MUST identify the version and the approved
source tree; the release record binds the tag and its squash commit to that
tree.

**GIT-041** Prereleases use the same flow with a prerelease version, for
example `release/v1.0.0-rc.1`. Version ordering follows Semantic Versioning
2.0.0:

```text
alpha.N < beta.N < rc.N < final
```

**GIT-042** Counters start at 1 and increase monotonically within each stage.
If tracked content changes after a release candidate, the next candidate gets
a higher number.

**GIT-043** A release candidate is deployed to integration or staging
environments only, never to production.

**GIT-044** The final release MUST NOT differ from its last accepted (tested)
release candidate other than in version metadata and changelog.

## Long-term support

**GIT-045** Create `lts/vN` only when a project commits to supporting major N
after `main` moves on. Branch it from the last `vN` release tag and document
its end of support.

- **GIT-046** Work on an LTS line follows the normal flow with the LTS branch
  as target: `feat/`, `fix/`, and `chore/` branches named `lts<N>-…`, and
  releases on `release/vN.Y.Z` cut from the LTS branch.
- **GIT-047** A fix that also applies to `main` lands on `main` first. It is
  then cherry-picked onto a branch from the LTS line with `git cherry-pick -x`
  and merged through the normal flow. If `main` no longer contains the
  affected code, fix directly on the LTS line and say so in the pull request.
- **GIT-048** Never merge `main` into an LTS branch or an LTS branch into
  `main`.
- **GIT-049** At end of support, delete the branch; tags and release
  artifacts remain.

## Approval and merge authority

### Approval modes

**GIT-050** Each repository declares who approves merges in `approval.mode`
of its `standards.toml`
([schema](schemas/repository-settings-v1.schema.json)). Without a
declaration, the mode is `owner`. "The owner" is the person accountable for
the repository.

| ID | Mode | Who approves a merge |
|---|---|---|
| **GIT-051** | `owner` (default) | The owner, for every merge. |
| **GIT-052** | `second-person` | A person listed in `approval.approvers` who is not the author. The author is the person who wrote the change or directed the agent that wrote it. |
| **GIT-053** | `pre-approved` | The owner, as in `owner`; except that an agent MAY merge without per-change approval a change that lies entirely in the classes listed in `approval.pre_approved`, is not risky, and has every required check green. |

| ID | Pre-approvable class | The change contains only |
|---|---|---|
| **GIT-054** | `docs-only` | documentation text; not specifications (`docs/specs/`), decision records (`docs/adrs/`), agent instructions, or standards settings. |
| **GIT-055** | `dependency-patch` | a patch-level update of existing dependencies in manifests and lockfiles; no new dependency. |
| **GIT-056** | `test-only` | added or corrected tests and test data; no test removed, skipped, or weakened. |
| **GIT-057** | `formatting` | output of the repository's configured formatter, without behavior change. |

**GIT-058** A risky change always needs a person's approval (the owner, or a
listed approver in `second-person` mode), in every mode. Risky changes are at
least:

- security-relevant code or configuration: authentication, authorization,
  secrets, cryptography, trust-boundary validation, sandbox and permission
  settings;
- releases and tags, including `release/*` branches and specification
  freezes;
- migrations of persisted data, schemas, or repository layout;
- breaking changes to a public contract;
- deletion of history or data, including force-pushes and branch deletion
  of `main` or `lts/*`;
- changes that remove, skip, or weaken a test or check;
- any change with a failing or skipped required check: a person decides
  whether it is fixed first or merged under a recorded exception
  (`VER-042`); an agent never merges it on its own; and
- a change an agent cannot classify with certainty.

**GIT-059** Changes to the approval settings themselves (`approval` in
`standards.toml`, branch protection, rulesets) need the owner's approval in
every mode.

**GIT-060** The pre-approved classes are the only standing permission. They
never authorize anything outside the declared classes, and an agent that
merges under them records the class and the check results in the pull
request. `approval.pre_approved` counts as the explicit request of `WRK-003`
for those classes only.

### Approval channels

**GIT-061** A required approval MAY be given either:

- as a recorded pull-request review; or
- as an explicit instruction from the approving person to the acting AI agent
  in the current, auditable working conversation.

**GIT-062** Approval is a human decision, not a particular review object. An
AI agent that has verified the proposed source and target, reported the
relevant checks and risks, and received explicit approval MAY perform the
merge on the approver's behalf. The agent records the approver and the
approval channel in the merge or release evidence.

**GIT-063** General standing permission (other than `GIT-060`), silence, an
ambiguous "looks good", or approval for a different revision does not
authorize a merge.

**GIT-064** Repositories MAY configure branch protection or rulesets to
require a recorded approving review. This is an optional, project-level
enforcement choice, appropriate when multiple maintainers, external
contributors, regulatory controls, or project risk justify it. It is not the
company default. A repository using conversational approval MUST NOT
configure a required review count that prevents the approved AI-agent merge,
unless the owner intentionally chooses to complete a recorded review as an
additional gate.

**GIT-065** An agent MUST NOT bypass a configured protection rule merely
because approval exists elsewhere. If repository settings are stricter than
the documented project policy, stop and reconcile the setting or obtain the
required recorded approval; do not use an administrator bypass as the
routine path.

**GIT-066** Before acting, an agent reports the branch type, source, target,
and, for a release, the version. An unclear target is a stop condition, not
permission to infer one. Before merging, it asks for explicit approval unless
a valid approval for the exact revision is already recorded or the change is
pre-approved under `GIT-053`. After approval, it may merge, tag, and continue
the authorized release sequence; publication that needs the host follows the
[host-phase standard](human-controlled-host-phase-execution.md). A
platform result such as GitHub's `REVIEW_REQUIRED` means the repository settings still demand a
recorded review; the agent reports the policy mismatch instead of bypassing
it.

## Protection and audit requirements

- **GIT-067** Repositories SHOULD protect `main` and `lts/*` branches with
  rulesets when the collaboration or risk profile warrants platform
  enforcement. Technical branch protection is optional for owner-operated
  repositories.
- **GIT-068** Whether enforced by the platform or by the documented agent
  workflow, prohibit force-pushes to `main` and `lts/*` and their deletion
  except at end of support or through an explicitly approved recovery
  procedure.
- **GIT-069** Squash merge is the only merge method into `main` and `lts/*`.
  The single exception is the
  [migration from version lines](#migration-from-version-lines).
- **GIT-070** Restrict tagging rights to the release role or its explicitly
  authorized automation.
- **GIT-071** Record every release as the
  [verification standard's release record](software-verification-and-release-engineering.md)
  defines it; fetch remote state immediately before ancestry and tag checks.

## History view

The standards ship a history tool. In a consuming repository run
`python3 .standards/git-graph.py --output git-graph.html` (in the standards
repository: `python3 scripts/git-graph.py --output git-graph.html`). It
writes one self-contained HTML page with three tabs: **History** (the commit
graph bottom to top, one commit per line with details, filters, multi-select,
and copy as text; it works for any merge strategy), **Releases** (all release
tags), and **Specifications** (every specification slug with its kind,
versions, and freeze tags).

## Migration from version lines

**GIT-072** This standard replaces the earlier promotion model (`vX.x-dev`,
`vX.x-pre-release`, `vX.x-release`, `vX.x-maintenance`, `phase/*`). Each
repository migrates once:

1. Inventory every non-`main` branch and its unique commits.
2. For each released older major, the owner decides: freeze it as `lts/vN`
   from its last release tag, or retire it after merging anything unique into
   `main`.
3. If a newer major line has diverged from `main`, first preserve the current
   `main` (as `lts/vN` or a tag), then make `main` point at the newer line
   with its history intact, so existing prerelease tags stay reachable. This
   is the only permitted non-squash change of `main` and needs explicit owner
   approval.
4. Delete the old version-line branches once nothing unique remains. Rename
   topic branches that use other prefixes to the prefixes above, or merge and
   delete them.

## Authoritative references

- [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow).
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/).
- [Git tag documentation](https://git-scm.com/docs/git-tag), including
  annotated and signed release tags.
- [git cherry-pick `-x`](https://git-scm.com/docs/git-cherry-pick).
- [Semantic Versioning 2.0.0](https://semver.org/).

## Agent briefing

> *GitHub Flow*, *Conventional Commits*, *50/72 Rule*: `feat/`, `fix/`,
> `chore/`, `spec/` from `main`; unclear target: stop. Squash-merge only with
> approval per `approval.mode` (owner, second-person, pre-approved classes);
> risky changes and failing checks always need a person. Feature: specs first;
> fix and hotfix cite `Spec:`. `release/vX.Y.Z` holds only `chore(release):
> vX.Y.Z`; tag the squash commit. `lts/vN`: `main` first, `cherry-pick -x`.
