# Standard design

Attribution: see ATTRIBUTION.md.

Test fixture: a minimal stand-in for `standard-design.md`, used by the tests
until the real meta-standard is merged. It has the sections and the procedure
that the tool needs.

## Purpose and scope

This standard says how a standard is written.

## Rule IDs

- **STD-001** Every normative rule has an ID, never reused.

## Normative language

- **STD-002** MUST and SHALL mark a requirement.

## Semantic Anchors

- **STD-003** Italic terms refer to the pinned catalog.

## Agent briefings

- **STD-004** Each standard ends with a short briefing.

## One owner per topic

- **STD-005** Each topic has one owning standard.

## Lifecycle of a standard

- **STD-006** A rule is retired, never deleted.

## Versions of the standards

- **STD-007** Versions follow semantic versioning.

## Kinds of standards

- **STD-008** A standard has one of seven kinds. A standard for a managed
  folder states the path, the file-name pattern, the required fields, the
  lifecycle, and the validation.

## Authoring a standard

Authoring starts at the idea behind the standard.

### Procedure

1. **Brief or concept.** Search the ideas folder `docs/ideas/` for an idea;
   when none exists, record one with `status: open` before any other step; the
   idea is adopted into a roadmap item before the brief is written.
2. **Outline or architecture.** Choose the kind and the sections.
3. **Rules.** Write the rules with IDs.
4. **Integrate.** Register the standard with `new-standard`.
5. **Verify.** Run `sync --check`.

## Agent briefing

> Write a standard from an idea; follow the five steps of the procedure.
