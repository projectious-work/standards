# v4.1.0

> Minor release: a project can keep a current choice of AI models per task type, and three recommendations show what checks, evaluations, and security models really cover.


Minor release: a project can keep a current choice of AI models per task type,
and three recommendations show what checks, evaluations, and security models
really cover. Everything is optional; there is nothing to migrate.

## Added

- [Model routing standard](https://github.com/projectious-work/standards/blob/v4.1.0/standards/model-routing.md) (`MRT-001` to
  `MRT-020`) and its skill `s-model-routing`: a project keeps in `models.toml`
  which AI model does which type of task, with prices, scores, and own results,
  each with source and date. The skill researches the values and proposes a
  change; a person approves it. Roadmap: RM-11.
  Spec: standards@v5, standards-architecture@v6, standards-model-routing@v1.
- `check` and `sync --check` read `models.toml` when it exists. Contradictions,
  models that the project cannot use or did not declare, and routes without
  evidence are errors. An old file is a warning, also with `--release`. A
  repository without the file sees no change.
- `standards.py model-charts [--check]` draws `docs/models/`: Pareto charts of
  quality against cost and a matrix of task types and models.
- `VER-045`: a required gate reports how many items it selected, and zero items
  is a failure unless the reason is recorded. Roadmap: RM-12.
- `ABL-044`: an agent under evaluation cannot reach the answers or graders, each
  attempt starts fresh, and the grader checks the resulting state. Roadmap:
  RM-12.
- `SEC-037`: the security model marks each protection as met, partly met,
  planned, or out of scope, with evidence for "met". Roadmap: RM-12.

  All three are recommendations (SHOULD); a product has nothing it must do.

## Changed

- `BUD-015` takes the model from `models.toml` where it has a route; `BUD-020`
  and `ABL-015` link to the model routing standard.


[GitHub release v4.1.0](https://github.com/projectious-work/standards/releases/tag/v4.1.0)


---
Source: https://projectious-work.github.io/standards/changelog/v4-1-0/index.md
