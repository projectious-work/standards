# Module guide of the standards tool

Source of `scripts/standards.py`. Each directory is a module with a public API,
the names its `__init__.py` imports; everything else in it is private. Pick the
row, open that directory's `__init__.py`, then only the file you need.

| Module | Owns |
|---|---|
| `main.py` | Entry point: mode, help, version. The text of `--help` is its docstring. |
| `commands/` | Arguments and flow of `install`, `sync`, `check`; calls the modules below. |
| `scaffold/` | `new-standard` and `new-bundle`. |
| `lint/` | Checks of the bundle's text: rule IDs, briefings, links, skills, placeholders, changes against a ref. |
| `impact/` | `impact`: every place that cites a rule. |
| `changes/` | `change-review`: the files of a change, the tests and checks that it touches, and the check of its review record. |
| `adherence/` | `adherence`: records of skills and broken rules in the messages of merges, and the text that asks for them. |
| `checks/` | `check-plan`: the matrix of checks, the table `[checks]`, and the check of a proof. |
| `releases/` | `release-tag`: checks of a merged release and its tag; form and order of release tags. |
| `review/` | `spec-page`: the HTML page for the approval of specification versions. |
| `drawing/` | Diagrams of a specification: reads the data, refuses what would be hard to read, draws SVG. |
| `theme/` | The look of generated pages: what a theme may hold, its contrast, and its style sheet. |
| `views/` | Generated skills, links, and the `AGENTS.md` block. |
| `repository/` | Checks of a repository, and `config`: `standards.toml` with its layers, `roadmap.yaml`, `DESIGN.md`, harness files, TODO markers. |
| `models/` | `models.toml`: its checks, quality and cost values, Pareto fronts, and the charts of `model-charts`. |
| `specs/` | `check-specs`: specifications, the rulebook of the page, answers, summaries, sections, and views, freezes, references and overlaps between them, ADRs, development notes, handover. |
| `bundle/` | What a bundle is: files, manifest, briefings, lock. |
| `formats/` | TOML, JSON Schema, YAML subset. |
| `foundation/` | Shared helpers: console and usage texts, files, git, Markdown, shared names. |

After a change, run `python3 scripts/build-standards.py`. It checks the module
boundaries (its docstring lists the rules) and writes `scripts/standards.py`.
