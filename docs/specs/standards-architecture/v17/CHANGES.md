# Changes from standards-architecture@v16

Rationale: a new project starts with working tools and recommended libraries (roadmap item RM-69).

- Added: `STA-079` (command `new-project`), `STA-080` (trial of the templates).
- Changed: `STA-003` (`new-project` only in source mode), `STA-016` (speaks of templates for standards only), `STA-022` (a
  new bundle gets no project templates), `STA-050` (folder of `new-project`), `STA-053` (texts that it replaces).
- Retired: none.

Files that differ from v16: `SPEC.toml` (version, `supersedes`, basis, `roadmap`, answers, views), `requirements.md` (the
requirements, two threats, trust boundary, data, title, basis reference), `interfaces.toml` (containers `project-templates` and
`template-trial`, content of `tool-repo`, modules `commands` and `scaffold`, `command.new-project`, two formats, header), `journeys.md` (A18, table
of the proofs, title, basis reference), `overview.md` (title, basis references, introduction, "Changes from v16" in place
of "Changes from v15", runtime view, deployment, D-27, D-28, one deviation, one risk, open points, release, trace),
`summary.md`, `diagrams/context.toml` and `diagrams/container.toml` (what is new; one box for
approval page and charts), `diagrams/components.toml` (removed).
