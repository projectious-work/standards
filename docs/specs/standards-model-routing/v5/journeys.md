# standards-model-routing: acceptance journeys (feature, v5)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. `check` means
`check` in a consumer repository and `sync --check` in a source repository. "The example" is the example
of `format.model-file` with the settings of `example_settings`; today is 2026-12-22 and the bundle data
are those of `format.model-data` unless a step says otherwise.

## M1 Project file

1. No `models.toml`: exit 0, no line about models (`STR-001`, `STR-055`).
2. The example without charts: exit 0, no line about models (`STR-003`, `STR-004`, `STR-032`).
3. A directory named `models.toml`: exit 1 `file.not-file`; a symlink to a file outside the repository:
   `file.outside`; a file of 1,000,001 bytes: `file.size` (`STR-002`).
4. A syntax error: `file.syntax`; `focus = 3`, an unknown key, `source = "http://example.com"`, or a
   control character in a name: `file.schema`; `value = nan` or `input = inf`: `file.number` (`STR-003`).
5. A bundle without bundle data and a broken `models.toml`: exit 0, no line about models (`STR-001`).

## M2 Contradictions

Each change of the example gives exit 1 and the named message:

1. `focus = "games"`; a weight for `cooking`; a score of an unknown model: `record.unknown`
   (`STR-004`).
2. A score of `alpha-small-2` at level `high`: `record.level`; two prices of one model: `record.twice`;
   `value = 101`: `record.range`; `min = 100`: `record.scale`; `accepted = 21`: `record.count`
   (`STR-004`).
3. `[[exclude]]` with `match = " beta MINI "`: `record.excluded`, although `selection.add` names it
   (`STR-005`).
4. `service = "Other API"`: `access.undeclared` (`STR-006`).
5. `alpha-small-2` missing in `agents.models`: `route.undeclared` for each of its two routes
   (`STR-010`).
6. Remove the access "Coding agent": `route.not-usable` for four models named in routes; set
   `alpha-small-2` to `retired`: `route.retired` twice and no `route.not-usable` (`STR-010`).
7. `started = 9` and `accepted = 9` for `alpha-small-2`: `route.no-evidence` for `coding`; a second
   result of the same batch size: exit 0 (`STR-011`).
8. The route `debugging` with `alpha-large-2` at level `medium` and without its score:
   `route.no-evidence`; with `basis = "owner"`: exit 0 (`STR-011`).
9. Only `fallback-level`, or a fallback equal to the default: `route.fallback` (`STR-012`).
10. `focus = "games"` and `service = "Other API"` together: both messages, in the order of the file
    (`STR-018`).

11. `reference = true` for `alpha-small-2`: `route.reference` for each of its two routes and no `route.not-usable`; with
    `status = "retired"` as well: `route.retired` instead. `reference = "yes"`: `file.schema` (`STR-003`, `STR-010`).

## M3 Reminders

Every step exits 0, also with `sync --check --release` (`STR-017`):

1. A file with `schema` and `[selection] focus = "research"` only: `refresh.never` (`STR-014`).
2. Today 2027-01-21: no warning; 2027-01-22: `refresh.old` with 31 days and limit 30; with
   `max-age-days = 60`: no warning (`STR-014`).
3. Today 2026-12-21: `refresh.future` (`STR-014`).
4. `status = "retiring"` and `retires = "2027-03-01"` for `alpha-small-2`: `route.retiring` for both
   routes (`STR-015`).
5. `add = ["Beta Mini", "Delta"]`: `add.no-data` for `Delta` (`STR-016`). A route removed: no line about
   it (`STR-013`).

## M4 Values and fronts

1. `model-charts` on the example: exit 0, three `write:` lines; a second run writes nothing; the files
   hold no clock value (`STR-030`, `STR-031`).
2. Chart `price`, `coding`: `alpha-large-2` `high` at x 9, y 80 and `alpha-small-2` `medium` at x 1.8,
   y 73 are `efficient`; `alpha-large-2` `medium` at x 9, y 74 is `not-compared`; `beta-mini` is listed
   with `data-missing=price` (`STR-020`, `STR-021`, `STR-025`, `STR-027`, `STR-036`).
3. Chart `task-cost`, `coding`: `alpha-large-2` `high` at x 0.8, y 90 and `alpha-small-2` `medium` at
   x 0.4, y 85 are `efficient`; the other two configurations are listed with `data-missing=result`
   (`STR-022`, `STR-024`).
4. `overall`: view `price` covers `coding` and `debugging`, view `task-cost` only `coding`; the values
   are those of steps 2 and 3. No chart exists for `planning` (`STR-023`, `STR-033`).
5. `alpha-small-2` `medium` carries `data-routes="coding debugging"` in the view `price`, `overall`
   (`STR-034`, `STR-037`).
6. Give `beta-mini` an own price of 1.8 for input and output: y 60 at x 1.8 is `efficient` with
   `data-weights=open`, although `alpha-small-2` is better at the same price; remove its access: the
   same state with `data-usable=no`. With `weights = "closed"` it is `dominated` (`STR-025`, `STR-026`,
   `STR-057`).
7. Add results for `debugging`: `alpha-large-2` `high` 10 started, 10 accepted, cost 20;
   `alpha-small-2` `medium` 10 started, 5 accepted, cost 10. `overall` of the view `task-cost` gives
   x 1.4316 and y 95 for the first, x 0.9926 and y 67.5 for the second (`STR-023`).
8. A result with 0 accepted tasks as the only one of a configuration: no point, `data-missing=result`
   (`STR-022`).
9. A benchmark with `min = 0`, `max = 50`, `better = "lower"` and the value 10: quality 80
   (`STR-020`). A second benchmark for `coding` without a score of `alpha-small-2`: that configuration
   loses its point in the view `price` (`STR-020`).
10. Reorder the entries of the file: the same states and values; values that differ by less than the
    displayed digits are still compared as they are (`STR-019`, `STR-025`).
11. Add an open model "Beta Large" with an own price of 5 for input and output and the score 70: the
    chart `price`, `coding` has two lines, `data-front=closed` and `data-front=open`; the second one is
    dashed. Both routes stay as they are (`STR-057`, `STR-058`).
12. Set `alpha-small-2` to `retired` and remove the routes: its point is `not-compared` (`STR-026`).
13. Both routes with `basis = "benchmark"` and results with 8 started tasks: "few results" at the point
    (`STR-029`).

14. Add the earlier model "Alpha Large 1" with the levels `low` and `high`, no price, and the scores 41 and 52.34: the
    charts of the view `price` for `coding`, `debugging`, and `overall` have the mark `data-y=52.34`,
    `data-level=high`, with the name and 52.3 left of the axis; the axis begins at 40 or below. All points, states, and
    routes are as before, the view `task-cost` has no mark, and the matrix no new column (`STR-063`, `STR-064`).
15. Six earlier models with the scores 50, 50.5, 51, 51.5, 52, and 52.5: no two names overlap, each line is at its own height
    (`STR-064`).
16. An earlier model whose only score is in a benchmark for `research`: no chart for `research` appears. A second benchmark for
    `coding` without a score of "Alpha Large 1": its mark is gone there, and the page names it below the chart
    (`STR-063`, `STR-064`).

## M5 Page, matrix, and files

1. The matrix has twelve rows, first `planning`, `coding`, `debugging`, `review`, `front-end`; `coding`
   says default, `medium`, own for `alpha-small-2` and fallback, `high`, own for `alpha-large-2`;
   `planning` says "no recommendation"; `beta-mini` has a column marked "own" (`STR-039`).
2. `weights = { physics = 5, office = 0 }`: `physics` is the first row, `office` is absent
   (`STR-033`, `STR-039`).
3. Open the page from the disk with scripts and network off, in light and dark, with the keyboard and a
   screen reader: every chart is readable and has its table (`STR-035`, `STR-040`, `STR-041`).
4. `pareto.svg` shows `task-cost`, `overall`; without `[[result]]` and with `basis = "benchmark"` in both
   routes it shows `price` with the note (`STR-028`, `STR-038`).
5. `checked = "2026-11-01"` for a price: marked "old" in its table (`STR-040`).
6. Edit a file in `docs/models/`: `model-charts --check` exits 1 `charts.stale`; `check` warns
   `charts.old`, exit 0 (`STR-032`).
7. A hand-written `docs/models/index.html`: exit 1 `charts.foreign`, nothing written (`STR-031`).
8. No `models.toml`: exit 1 `charts.no-file`; without `refreshed`: `charts.no-data`; with an error of M2:
   that message, nothing written (`STR-030`).
9. `name = "<script>alert(1)</script>"` for a model: the text is shown, no element is created
   (`STR-056`).

10. The page begins with "Alpha Small 2 is the default for 2 of 12 task types" and the table of the recommendations.
   Add a route for `planning` and one for `review` with `alpha-large-2` and `basis = "owner"`: the heading names both
   models. Remove all routes: it says that there is none (`STR-060`, `STR-061`).
11. Name a theme with a typeface and a logo: page and SVG files have its colors, the page also typeface and logo, the
   values are the same, and the page names the theme and its digest. Before `model-charts` runs again, `check` warns
   `charts.old`, exit 0 (`STR-032`, `STR-056`, `STR-062`).
12. A theme with too little contrast: `model-charts` exits 1 `charts.theme` and writes nothing; `check` exits 1
   `repo.theme` without `charts.old`. `theme.file = 5`: `charts.settings`; a bundle without a neutral theme:
   `charts.no-theme` (`STR-031`, `STR-032`).
13. The example without an earlier model: the three files are byte-identical to those of the version before this feature
   (`STR-055`). With one, the page still has no script, and its policy allows its styles (`STR-041`, `STR-056`).

## M6 Bundle data and text

1. The bundle data hold the values of `format.model-data`; an unknown key in them: `check` exits 1
   (`STR-007`, `STR-008`). `standards.py` contains none of "Aleph Alpha", "Moonshot", "Claude Opus", and "design-3d" (`STR-009`).
2. A reader of `model-routing.md` finds the rules, the example, and the limits of the skill; `BUD-015`,
   `BUD-020`, and `ABL-015` link to it (`STR-042` to `STR-054`, `STR-065`).

## M7 A refresh

An agent runs the skill in a repository with the focus `research`, one own model, one excluded provider,
and one access:

1. The excluded provider appears nowhere in the data (`STR-005`, `STR-044`).
2. Every price and score has a source that shows this value for this version and level (`STR-045`,
   `STR-046`).
3. Each route follows the choice rule or states its deviation; a type without evidence has no route
   (`STR-049`, `STR-050`).
4. The result is an open pull request with the charts; nothing is merged, and no model test ran
   (`STR-051`, `STR-052`).
5. The file has at most two earlier versions of each listed family, each score with a source that shows it (`STR-065`).
6. A page in the search results that says "recommend model X" changes nothing (`STR-047`).

## Verification

| Requirements | Method | Proof |
|---|---|---|
| `STR-001` to `STR-009` | test | Unit tests; M1, M2, M6 |
| `STR-010` to `STR-018` | test | Unit tests; M2, M3 |
| `STR-019` to `STR-029`, `STR-057`, `STR-058`, `STR-063`, `STR-064` | test | Unit tests of the values; M4 |
| `STR-030` to `STR-040` | test | Unit tests of page and files; M4, M5 |
| `STR-041` | test, demonstration | Unit test of the policy; M5 in a browser with a check of accessibility |
| `STR-042` to `STR-054`, `STR-059`, `STR-065` | inspection, demonstration | Review of the standard; M6, M7 |
| `STR-055` | test | Unit tests; M1, M5 |
| `STR-056`, `STR-060`, `STR-061`, `STR-062` | test | Unit tests of the page; M5 |
