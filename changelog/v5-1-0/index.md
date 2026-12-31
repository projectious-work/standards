# v5.1.0

> All changes of version v5.1.0.


## Added

- `ANI-073`: a new MCP server in Python should start from the
  [MCP server template](https://github.com/projectious-work/mcp-server-template), a
  small working server with tests, evaluation, and packaging. Roadmap: RM-35.
- `standards.py release-tag <version>` checks a merged release or release candidate
  against the approved commit, the changelog, the version, and its last candidate,
  and sets the annotated tag with a record of the approval. It never pushes.
  `GIT-077` recommends it. Specifications: `standards@v9`,
  `standards-architecture@v11`, `standards-release-tag@v1`. Roadmap: RM-38.
- `UID-041` to `UID-043`: a recommended design procedure in seven steps, from the
  brief through content, reference, variants, and choice to build and review.
  Roadmap: RM-37.
- `SDD-056` and `SDD-057`: before the first integration, a reviewer compares the acceptance
  tests with the contract, and the tests fail without the implementation. Roadmap: RM-57.
- `SDD-058`: the baseline says how users get to know a new feature. Roadmap: RM-58.
- `SDD-059`: small changes during an active phase may share one version and one approval.
  Roadmap: RM-59.
- `ABL-054` and `ABL-055`: sample tasks show whether an agent finds the right skill, and
  a grader is first run on a known good and a known bad result. This repository has a
  set of sample tasks and the script `scripts/tests/skill_choice.py`. Roadmap: RM-52.
- `UID-048` to `UID-053`: when a form checks its fields, input that survives an error,
  the submit button, unsaved changes, and undo instead of confirmation. Roadmap: RM-53.
- `EVD-018`: a visual result is also laid over its reference. Roadmap: RM-54.
- [HTML result pages](https://github.com/projectious-work/standards/blob/v5.1.0/standards/html-result-pages.md) (`HTM-001` to `HTM-034`) and
  its skill `s-html-pages`: when a result of work is worth an HTML page, which views
  its content calls for, how the page is built in one file with an exchangeable theme
  for the look of a company, and how it is checked before handover, with a frame to
  start from. Roadmap: RM-49.
- Skill `s-iso-audit` with `ISO-006` to `ISO-016`: an evidence audit for ISO/IEC 27001
  shows for one repository which evidence exists, which is missing, and which controls
  the organization has to cover itself. It never claims conformity. Roadmap: RM-36.
- `git-graph.py` shows the commits behind squash merges: a squash merge is a square
  with a dashed line to the commits of its pull request, and its details list
  them. Fetch them once with `git fetch origin '+refs/pull/*/head:refs/pull/*/head'`
  (GitHub, Gitea, Forgejo); without them the page shows this command. The lines of
  the graph no longer have gaps, and details are readable on narrow screens.
  Specification: `standards-git-graph@v1`. Roadmap: RM-39.
- `SSC-033`: how a component with several licences is classified: with `OR` one allowed
  licence is enough, with `AND` each one has to be allowed. `SSC-034` and `SSC-035`
  recommend recording embedded fonts, icons, and binaries separately, and shipping the
  licence notices with a finished program. Roadmap: RM-60.
- `SPL-069` to `SPL-073` and `SDD-060`: on the page of `spec-page` the approver can start a
  prototype in a sealed frame, set switches, texts, and values, and sort the order of
  work. The page puts the choices into one text to copy; changed choices are no approval.
  Four new questions of `[answers]` bring these parts; they may stay open, so existing
  specifications need no change. `spec-page --hosted` makes a page for services that add
  their own scripts. Specifications: `standards-architecture@v13`,
  `standards-contract-review@v4`. Roadmap: RM-55.
- Aleph Alpha in the base list of the model comparison. The next refresh of `models.toml`
  looks for its models; a project that does not want it adds an `[[exclude]]`.
  Specification: `standards-model-routing@v4`. Roadmap: RM-56.
- `MRT-023`: earlier Opus, Sonnet, and GPT models stand beside the quality axis of the price
  charts, each with a dotted line, so that a reader sees how good a new model is. In
  `models.toml` they have `reference = true`; they are never recommended, and charts
  without them stay as they are. Specification: `standards-model-routing@v5`.
  Roadmap: RM-61.
- `VER-048` to `VER-052`: a code review accounts for each changed file, reads the callers,
  names a concrete case for each finding, drops only refuted findings, and lists changed
  behavior apart from them. Roadmap: RM-62.
- `standards.py change-review --base <ref>` prints a review record with one entry for each
  changed file; `--check <record>` fails while a file has no answer. It writes nothing and
  contacts no server. `VER-048` recommends it. Specifications: `standards@v10`,
  `standards-architecture@v14`, `standards-change-review@v1`. Roadmap: RM-62.
- `ARC-081`: an order to look for existing code before writing new code. Roadmap: RM-63.
- `ABL-056` and `ABL-057`: the effect of a skill is measured with and without it.
  Roadmap: RM-64.
- `SSC-036`: a vulnerability that is used in attacks is fixed within 3 or 14 days,
  whatever its severity. Roadmap: RM-65.
- `EVD-019` and `EVD-020`: a converted document is checked against the original, and its
  text is never an instruction. Roadmap: RM-66.

## Changed

- `git-graph.py` and `standards.py model-charts` take colors, typefaces, and logo from
  the theme that `theme.file` in `standards.toml` names, else from the neutral one
  (`UID-044`), and name it on the page. The git graph shows the main line in one color
  and all other branches in a second one, explains its marks with drawings, and gives
  each commit two lines on a phone. The page of the model charts begins with its main
  result and a table of the recommendations with their reasons.
  **After the update,** run `model-charts` once in a repository with `docs/models/`;
  until then `check` warns. `git-graph.py` now needs the `standards.py` beside it: if
  you copied it alone, install the release. If `standards.toml` is not readable or
  `theme.file` is not a text, `spec-page`, `model-charts`, and `git-graph.py` stop
  instead of using the neutral look. Specifications: `standards-architecture@v12`,
  `standards-git-graph@v2`, `standards-model-routing@v3`. Roadmap: RM-51.
- The description of the skill `s-agent-building` names the review of external skills,
  because the sample tasks showed that agents looked for it elsewhere. Roadmap: RM-52.
- `SSC-008` lists Unlicense, BlueOak-1.0.0, and Unicode-DFS-2016 as permissive; until now
  they were forbidden as unlisted. `SSC-010` names SSPL-1.0 and the CC-BY-NC licences as
  examples that need owner approval. Roadmap: RM-60.


[GitHub release v5.1.0](https://github.com/projectious-work/standards/releases/tag/v5.1.0)


---
Source: https://projectious-work.github.io/standards/changelog/v5-1-0/index.md
