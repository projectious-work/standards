# RM-52 Tested choice of skills and graders

## 2026-12-25 Implementation

- **Scope:** `ABL-054`, `ABL-055`, 60 sample tasks for the 28 skills of this
  repository (`scripts/tests/fixtures/skill-choice.toml`), and
  `scripts/tests/skill_choice.py`, which prints the prompt without the answers and
  grades the answer of a model.
- **Tasks:** two for each skill and four that need none, in English and German.
- **A new skill needs two tasks:** a unit test fails without them.
- **Control cases:** the unit tests show that the grader accepts the right answers and
  rejects empty, constant, and single wrong ones (`ABL-055`).
- **Not run yet:** no model has answered the tasks, so nothing is known about how good
  the descriptions are. The tasks and their answers come from one author.
