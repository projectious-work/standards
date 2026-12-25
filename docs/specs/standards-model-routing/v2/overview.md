# standards-model-routing: overview (feature, v2)

Non-normative. Basis: `standards-architecture@v8`. Roadmap items RM-11 and RM-34; idea
`docs/ideas/2026-12-22-model-routing-skill.md`.

## Approach

Three parts work together:

1. **The skill** `s-model-routing`, generated from the new standard `model-routing.md`. An agent follows
   it to research models and to propose which model takes which task.
2. **The project file** `models.toml`. A person states the focus, extra models, exclusions, and accesses.
   The refresh adds models, prices, scores, and routes, each value with its source and date.
3. **The tool.** `check` finds mistakes and reminds of an old file; `model-charts` draws the Pareto
   charts and the matrix. It works offline and gives the same picture for the same file.

The research is the agent's work, because sources change their form often. The calculation is the tool's
work, because it has to be repeatable.

## Decisions

Of the owner, 2026-12-22:

- Procedure in the standards, data in the project; a reminder instead of a timer; the skill proposes and
  a person approves; benchmarks are only a start.
- A base list plus the project's own models minus its exclusions. The base list comes from the owner's
  briefing, plus xAI.
- Twelve task types and four focuses. A project changes its focus when it moves on.
- Pareto charts and a matrix that also show which model the project uses for which task.

Defaults set in this version, which the owner left open:

- **One focus, plus weights for single task types.** A mixed project shifts weights; two focuses would
  need a rule for combining them. The weights 3 and 1 give the five types in front of `software` about
  two thirds of the total, close to the 60% for coding in the briefing.
- **30 days, 10 results, 90%.** Reminder limit, results that count as evidence, and how close to the best
  a cheaper default must come. They are data of the bundle, so a release can change them; a project can
  change the first.
- **An undeclared model or service is an error.** `ABL-015` already forbids its use. `models.toml` never
  grants permission; `standards.toml` does.
- **No score is estimated.** An overall value needs all covered types. This leaves gaps in the charts,
  which the page lists.
- **In the price view only the best level of a model is compared.** All levels share one token price, so
  the front would otherwise always reject the lower ones, although they use fewer tokens.
- **Self-hosted models** may state their own cost; without one they stay in the matrix and leave the
  price view.
- **HTML page and two SVG files.** The page explains; the SVG files show in a pull request.

Of the owner, 2026-12-24 (this version):

- **Two fronts.** One line for models with closed weights, one for open weights, so that the best open
  models are visible next to the frontier.
- **All researched models are compared,** also those the project cannot use. The chart shows the market;
  the routes still name usable models only.
- **A note on subscriptions.** Providers publish no exact relation between token price and allowance, so
  the tool gives no number.

## Not part of this version

A recommendation for each of the briefing's 44 activities, automatic splitting of tasks, running the
recommended models, a comparison with other routing tools a repository uses (`STD-014`: the project file
is the one the standards read), and published costs per benchmark task.

## Risks

- **Few benchmarks for some types.** 2D and 3D design, physics, and office documents may have none. Then
  the type has no recommendation until the project has results or a person chooses.
- **Benchmarks measure other tasks than the project's.** The basis of each route is visible, and own
  results replace it from ten tasks on.
- **A refresh costs tokens in every project.** It is limited to three models per provider and to the
  types in front first, and a person starts it.
- **Always-on words.** The new skill description adds up to 40 words to every session; 970 of 1,100 are
  used at v4.0.0.

## Trace: architecture requirements to feature requirements

| STA | STR |
|---|---|
| `STA-059` | `STR-001` to `STR-006`, `STR-010` to `STR-018` |
| `STA-060` | `STR-007` to `STR-009` |
| `STA-061` | `STR-019` to `STR-041`, `STR-057`, `STR-058` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-050`, `STA-051`, `STA-053` | `STR-002`, `STR-031`, `STR-056` |
| `STS-043` to `STS-045` (concept) | `STR-042` to `STR-054`, `STR-059` |
