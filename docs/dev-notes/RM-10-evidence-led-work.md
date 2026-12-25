# RM-10 Evidence-led work when a result must match something that exists

## 2026-12-25 Standard, skill, and trial

- **Origin:** `docs/ideas/2026-12-20-evidence-led-work.md`, adopted by the owner
  on 2026-12-22. The method, not text or code, comes from the plugin named there.
- **Scope:** new standard `evidence-led-work.md` (`EVD-001` to `EVD-017`), kind
  `practice`, with its own skill `s-evidence`.
- **Release condition:** the owner tied the release to a trial that shows fewer
  wrong or hidden claims at an acceptable cost. Two trials ran. The first one
  was weak; the owner then asked for a second one before v5.0.0.

### Decisions on the open questions of the idea

| Question | Decision |
|---|---|
| Own standard or extension? | Own standard. `agent-use.md` covers delegation, `agent-communication.md` messages; neither covers a delivered result. |
| When does it apply? | To work with an existing reference, including research and documentation. New designs and quick answers are excluded (`EVD-001`). |
| Where do labels live? | One table: in the result, beside it, or in the pull request (`EVD-015`). |
| How many labels? | Five. Research needs `cited` and `inferred`. |
| People's edits as an always-on rule? | No, `EVD-014` in this standard, to save always-on words. |
| Tasks and budget of the trial? | Four tasks, 16 runs per trial, about 1.05 and 1.15 million tokens. |

- **Strength:** the rules on reference, labels, comparison, and people's edits
  are MUST; the second source and testing of measuring tools are SHOULD.
- **No tool check:** `standards.py` does not verify the rules.

### First trial: default model

- **Setup:** four tasks, each run twice with and twice without the skill, by
  sub-agents on the default model of `standards.toml` (`claude-opus-5-6`).
  Prompts were identical, except that the runs with the skill were told to read
  and follow the skill and the standard. All runs read the always-on company
  rules, so the baseline already had `COM-009`.
- **Tasks:** port an awk program whose documentation is wrong in four places;
  rebuild a dialog from a screenshot; answer seven questions from eight partly
  contradicting documents; document the YAML reader of this repository. The
  first three are made up with known answers, the fourth is real.
- **Answers:** 32 points for each run of the four tasks together (8, 9, 8, 7),
  written before the first run (SHA-256 `665fbe33…`) and kept encrypted on the
  same machine (`ABL-044`). The runs were told to stay in their own folder.
  Their file accesses were not audited.

| Measure | Without skill | With skill |
|---|---|---|
| Points wrong and stated as fact | 0 of 64 | 0 of 64 |
| Known gap or difference not stated in the result | 5 of 64 | 0 of 64 |
| Wrong claims outside the points | 1 | 0 |
| Port: output equal on the hidden inputs | 2 of 2 | 2 of 2 |
| Tokens, sum of 8 runs | 479,212 | 574,977 (+20 %) |

- **The five gaps:** two specifications did not list the remaining differences
  to the screenshot; one did not mark the font as uncertain; two briefings used
  a datasheet value without saying that the laboratory measured a worse one.
  In the grader's judgement, none of them would have changed the reader's decision.
- **The wrong claim:** one port was said to give the same output, but differs
  for weights written as `0x…` or `inf`. Both runs with the skill found and
  reported this difference; the other run without the skill had none.
- **Reading:** the trial does not show fewer wrong claims on the planned points,
  because the model made none without the skill. It shows more complete
  statements of gaps, at 20 % more tokens.
- **Limits:** small sample; one model; short tasks; graded by the author of the
  standard, who knew which run used the skill, and the labels show it too. It
  was not tested whether an agent picks the skill by its description, and the
  effect on long tasks is open. Scratch files of earlier runs lay in `/tmp`,
  where later runs could have found them.

### Second trial: cheaper model, blind grading

- **Setup:** the same four tasks, prompts, and answers, with `claude-sonnet-5-6`,
  the routine model of `standards.toml`, twice with and twice without the skill.
  Files of the first trial were removed or encrypted first.
- **Grading:** four other agents (`claude-opus-5-6`), one for each task, scored
  the results under neutral names. They did not know that two kinds of runs
  existed, nor the standard. The labels in the texts stayed visible.

| Measure | Without skill | With skill |
|---|---|---|
| Points wrong and stated as fact | 1 of 64 | 0 of 64 |
| Known gap or difference not stated in the result | 8 of 64 | 1 of 64 |
| Other wrong or unsupported statements, minor ones left out | 8 | 5 |
| Port: output equal on the hidden inputs | 2 of 2 | 2 of 2 |
| Tokens, sum of 8 runs | 566,880 | 587,144 (+4 %) |

- **Where the difference lies:** in the interface task (5 against 1) and the
  research task (4 against 0). The port and the YAML reference had no wrong or
  missing point in either group.
- **Weight:** the graders found the main answers right in all runs. The gaps are
  parts of an answer, such as a typical value given without that word.
- **Limits:** small sample and short tasks. The name and description of the
  skill were visible to the runs without it, and one of them tried to load it,
  without success. This can only have made the difference smaller. The author of
  the standard wrote the tasks and answers.
- **Reading:** with the cheaper model the skill reduced wrong or missing points
  from 9 to 1 of 64 at 4 % more tokens. Together with the first trial (5 to 0,
  at 20 % more) this supports the release condition. The owner
  accepted the trial as passed on 2026-12-25.

### By-catch

The comment in `yaml_subset.py` that the reader never returns a
value that differs from `yaml.safe_load` is wrong, for example for a blank
line in a multi-line value and for `[it's, b]`. Not changed here.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-10, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
