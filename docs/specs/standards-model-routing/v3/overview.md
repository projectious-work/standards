# standards-model-routing: overview (feature, v3)

Non-normative. Basis: `standards-architecture@v12`. Roadmap items RM-11, RM-34, and RM-51; ideas
`docs/ideas/2026-12-22-model-routing-skill.md` and `docs/ideas/2026-12-25-pages-of-commands.md`.

## Goal

A project knows which model does which type of task and why, and a reader of the page gets this answer first, in the
look of the company.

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

## Scope and non-goals

New in this version: the beginning of the page and its look. The research, the values, the fronts, and the matrix stay
as they are.

Out of scope: a recommendation for each of the 44 activities of the first briefing, automatic splitting of tasks,
running the recommended models, a comparison with other routing tools a repository uses (`STD-014`: the project file is
the one the standards read), published costs per benchmark task, and a switch between light and dark.

## Success criteria

- The first screen of this repository's own page names the default of each task type in front.
- The values in the charts of this repository are the same before and after the change; a test compares them.
- An automatic check of accessibility finds nothing at 320, 390, and 1,440 CSS pixels in both appearances.

## Assumptions and dependencies

`standards-architecture@v12` is frozen; it lets the charts use the theme. The format of the theme is that of
`standards-contract-review@v2`.

## Decisions and alternatives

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

Of the owner, 2026-12-25 (this version): the page of the charts is rebuilt like the sample page of RM-51. With it:

- **The answer comes first, as a sentence and a table.** Rejected: the matrix alone at the top, because it does not
  give the reasons and a phone shows only a part of it.
- **The titles of the charts stay questions** (`STR-035`). A result as title would need a sentence that a program
  makes from a front, and it could claim more than the data show.
- **One color for each kind of weights, one for the rest.** The ring of a model in use has the accent color of the
  theme and is told apart by its shape. A color for each provider: rejected, no theme has twelve that differ enough.
- **The theme makes charts old.** Leaving it out of the check: rejected, a page could then keep the old look without
  anyone noticing. It stays a warning.

## Risks

| Risk | Level | Response |
|---|---|---|
| Few benchmarks for some types, so they have no recommendation | medium | The table says so; own results or a person fill the gap |
| Benchmarks measure other tasks than the project's | medium | The basis of each route is visible, and own results replace it from ten tasks on |
| A refresh costs tokens in every project | low | Three models per provider, types in front first, and a person starts it |
| The heading is read as advice for every task | low | It names the number of task types, and the table follows directly |
| In a theme the accent has the same color as closed weights | low | The ring is a shape of its own, and the legend names the model in use |

## Open points

None.

## Release and rollback

A repository with charts runs `model-charts` once after the update and commits the three files. Until then `check`
warns and does not fail. It is a minor version. To take it back, install the previous release and run the command
again.

## Trace: architecture requirements to feature requirements

| STA | STR |
|---|---|
| `STA-059` | `STR-001` to `STR-006`, `STR-010` to `STR-018` |
| `STA-060` | `STR-007` to `STR-009` |
| `STA-061` | `STR-019` to `STR-041`, `STR-057`, `STR-058`, `STR-060`, `STR-061` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STA-050`, `STA-051`, `STA-053` | `STR-002`, `STR-031`, `STR-056` |
| `STS-043` to `STS-045` (concept) | `STR-042` to `STR-054`, `STR-059` |
| `STA-068` | `STR-056` |
| `STA-071` | `STR-062` |
