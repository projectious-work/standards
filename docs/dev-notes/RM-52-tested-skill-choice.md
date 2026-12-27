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
- **Limit:** the tasks and their answers come from one author.

## 2026-12-25 First run with a model

- **Setup:** one run, Claude Opus 5.6 as a sub-agent that read only the prompt. The
  tasks now stand in a mixed order, because the file groups them by skill and that
  order gave the answers away.
- **Result:** 59 of 60 correct, also all four tasks that need no skill.
- **The miss:** "I found a finished skill on the web. What do I have to check before we
  use it?" (in German) went to `s-security` instead of `s-agent-building`. The rules
  `ABL-046` to `ABL-048` answer it, but the description of `s-agent-building` does not
  mention skills from outside.
- **Next:** add that to the description once the open changes to it are merged, and run
  the tasks again.
- **Limits:** one run of one strong model. Smaller models were not tried, and each task
  asks for one skill only. In real work an agent also has to notice by itself that it
  needs a skill.

## 2026-12-25 Repair of the miss

- **Change:** the description of `s-agent-building` now names "vetting external skills".
- **Result:** 64 of 64 correct, with two new tasks each for `s-iso-audit` and
  `s-html-pages`. One run with Claude Opus 5.6.
- **Not solved:** external plugins and MCP servers are not named. The full wording broke
  the limit of 1,100 always-on words once a new skill was added.
- **Limits:** the tasks are easy for a strong model. A right answer in all of them does
  not show that a smaller model manages it too.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-52, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
