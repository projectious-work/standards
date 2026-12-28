# RM-48 Specifications say only what holds today

## 2026-12-28 Three corrected specifications

- **Specifications:** `standards@v11`, `standards-architecture@v15`, `standards-authoring@v5`,
  approved on 2026-12-28 and frozen with PR 160, 161, and 162. They correct the findings in
  [RM-33](RM-33-specifications-as-a-whole.md). The tool behaves as before.
- **Repeated requirements:** `standards-authoring` retires nine: six about the finished delivery
  of v3.1.0 and three that `standards-architecture` states. It has 70 of at most 80 now. The five
  real repeat warnings of `check-specs` are gone. Four remain on purpose: they use the same words,
  but for different files or commands of the tool.
- **Threat model:** of 17 protections, 9 are `met` and 8 `partly met`.
- **Names of tests:** docstrings cite the requirements that hold now. Functions such as
  `test_sau_044_...` keep their name, because the frozen threat tables cite it as evidence.
- **Review:** another agent, two rounds, 15 and 3 findings, all worked in.

## 2026-12-28 Open

- **Symlinks among the data files of a bundle:** the tool follows `bundle.toml`,
  `settings.toml`, `model-routing.toml`, and `review-parts.toml` out of the repository, and a
  message can show a line of the target. `read_inside` exists and is used for `standards.toml`
  and `roadmap.yaml` only.
- **History page:** no test shows that `git-graph.py` ignores a `standards.py` in the repository
  that it shows. A trial by hand showed that it does.
- With either fix, the next `standards-architecture` has to update the row of its threat table.
