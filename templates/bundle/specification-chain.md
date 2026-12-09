# Specification chain

## Purpose and scope

This standard defines how work moves from an idea to a released change, and where the files of each step live. It applies to every repository of the bundle.

## Layout

Folder: {{decide: specifications folder path}}

Required fields: {{decide: fields of a specification record}}

Lifecycle: {{decide: states of a specification and the changes each state allows}}

- **SPC-001** Work follows the chain idea, roadmap item, concept, architecture, and feature or fix; a change on the main branch follows the branch and release rules of `GIT-001`.
- **SPC-002** Specifications live in the folder named above, one directory per subject and version.
- **SPC-004** A frozen specification never changes; a change creates the next version.

### Ideas

- **SPC-006** Each idea is one file in the ideas folder {{decide: ideas folder path}} (suggested value: `docs/ideas/`), named by the pattern {{decide: idea file-name pattern}} (suggested value: `<YYYY-MM-DD>-<slug>.md`).
- **SPC-007** An idea file starts with front matter. The fields `title`, `status`, `recorded`, and `source` are always present; the fields the status requires are {{decide: front matter fields by status}} (suggested: `roadmap` for `adopted`, `rationale` for `declined`, `supersededBy` for `superseded`).
- **SPC-008** The statuses are `open`, `adopted`, `declined`, and `superseded`; a status changes only forward from `open`.
- **SPC-009** An adopted idea becomes a roadmap item in {{decide: roadmap file path}} before any specification for it exists.
- **SPC-010** The chain runs from the idea to the roadmap item, to the concept, to the architecture, to the feature or fix; each step names the step before it.

## Names

File-name pattern: {{decide: file-name pattern of specification directories}}

- **SPC-003** A specification directory is named by its subject and version, in lower case, with no spaces.

## Validation

Checked by: {{decide: tool check or review step that validates specifications}}

- **SPC-005** A specification is validated before it is frozen; the ideas folder is checked in review, and no tool check reads it.

## Agent briefing

> Work follows the chain from idea to roadmap item to specification.
> Record an idea before writing a standard or specification.
> A frozen specification never changes; create the next version.
