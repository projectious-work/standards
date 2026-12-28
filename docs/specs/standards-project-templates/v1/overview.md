# standards-project-templates: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v17`. Roadmap item RM-69; idea
`docs/ideas/2026-12-27-project-templates-per-language.md`.

## Goal

Whoever starts a project gets a working layout with the recommended tools and libraries of its language, and can replace
each of them in the configuration of the project.

## Scope and non-goals

In scope: eight templates, the command that makes a project from one, its trial, a table of libraries by topic, and the
table `[libraries]`.

- No template for web services, libraries, or user interfaces with a framework.
- No update of a project from a later template.
- No search of the code for libraries that differ from the table; the linter reports banned ones (`LNG-PY-021`).
- The template for MCP servers stays in its own repository (`STS-008`).
- No guide for assembly of its own; it has no project layout and hardly any libraries.

## Success criteria

- The next three new repositories start from a template, or the development note of RM-69 says why not.
- The trial before each of the next three releases finds what no longer fits together, before a project does. If it
  finds nothing in three releases, it may run less often.

## Assumptions and dependencies

- Whoever starts a project has a checkout of a release of the standards, as for `install`.
- The toolchain of the language is installed; the command does not install it.
- RM-70 replaces `scripts/check.sh` by one entry point per occasion. Whichever comes second adapts the templates.

## Decisions and alternatives

- **Templates in this repository.** A guide and its template change in one pull request. One repository per language:
  rejected by the owner on 2026-12-28, because every change of a guide would need a second pull request elsewhere.
- **All eight languages at once,** decided by the owner on 2026-12-28 instead of four first.
- **A working example instead of gaps to fill,** as in RM-35. Only a working example can be tried out.
- **The template uses a real name, `starter-app`,** which the command replaces. Placeholders such as `{{name}}`: rejected,
  the template itself could then not be built, linted, or updated by its package manager.
- **The command starts no package manager.** The tool promises to work offline (`STA-002`). The user starts two commands.
- **Copier:** rejected. It can update projects, but each project would depend on one more tool.
- **Licence 0BSD.** With MIT, every new project would have to carry the notice of the template.
- **C and C++ read a text format, not JSON.** The C guide advises against parsers of its own, and a JSON library only for
  the example would be a dependency without a purpose.
- **C++20,** because GCC, Clang, and MSVC support it; GoogleTest, fetched by CMake with a content hash, so that no second
  package manager is needed.
- **`web` as one guide** for HTML and CSS, because no project has one without the other. Its tools run on Node.js.
- **The fingerprint of Zig is computed from the name.** A random one would give other files on each run (`STA-004`).
  Two projects of the same name get the same one, which matters only
  when both are published as packages; the README of the template says how to renew it before publishing.
- **Code does not depend on the length of the name.** A formatter wraps and sorts lines by it, so a check that passes for
  one name fails for another; a review found this in C, C++, Rust, and Python. C and C++ have a fixed prefix instead.
- **Only files that git tracks are copied.** What work on a template leaves behind, such as `.env` or installed
  packages, must not get into a project.
- **`commands` runs the parts one after another:** `scaffold` creates the files, then the existing installation runs. So
  no module is added, and `scaffold` does not depend on `commands`.
- **The gate script needs no declared shell guide.** Otherwise every project would need two more programs for one short script.
- **Values of `[libraries]` never enter `AGENTS.md`.** Free text from settings could carry instructions; agents read
  `standards.toml` first anyway.

## Risks

| Risk | Level | Response |
|---|---|---|
| Templates get old between releases | medium | The trial is required before each release, with updated versions |
| The trial runs downloaded packages with the rights of the person who starts it | medium | Accepted: versions are pinned and a week old; the same happens in each project |
| The trial needs eight toolchains, and somebody skips some | medium | A skipped language is reported as not checked and fails |
| A recommendation is a matter of taste | low | Each project can replace it with one line |
| A pinned version has a known vulnerability until the next release | medium | The host reports it for the lockfiles in this repository; a new project updates before its first release |
| The rules for `SPT-023` are outdated soon, when typescript-eslint supports TypeScript 7 | low | The trial shows it; the guide is changed without a new contract, because it only has to name a way that works |

## Open points

None.

## Release and rollback

Everything is new or a recommendation, so this part fits into a minor release. Existing projects do nothing. The command
can be removed without an effect on projects that were made with it. A project that goes back to an older release removes
`[libraries]` and the languages `cpp` and `web` from its settings.

## Trace: architecture requirements to feature requirements

| STA | SPT |
|---|---|
| `STA-002`, `STA-004` | `SPT-007` |
| `STA-003` | `SPT-001` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-050` | `SPT-003`, `SPT-006` |
