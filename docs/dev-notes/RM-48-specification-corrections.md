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

## 2026-12-28 Symlinks that leave the repository

- **What was open:** more than the first review saw. Beside the data files, a linked directory
  in the bundle could put text from outside into a generated skill, and a linked standard or
  template into a new bundle or standard. The review of the first fix found this.
- **Bundle:** each command first looks for links in `standards/` or `.standards/`, `templates/`,
  `LICENSE-CODE`, and `scripts/git-graph.py`. If one leads out of the repository, the command
  names it and exits with 1 before it reads the bundle. This comes before the check of the
  arguments, except in `new-standard`. Directories behind a link inside the repository are
  searched too. Such links are otherwise treated as before; most places refuse them. A link to nothing is reported as a missing file, as before.
- **Specifications:** a version with a link that leads out was reported before and is now not
  read any more; `check-specs` could show a value from the target.
- **Other files:** `install` does not trust a linked `lock.json` of the target; `impact` and the
  search for TODO markers skip files behind a linked directory; the charts and old generated
  skills are not read through a link; `git-graph.py` refuses the theme of a linked `standards/`.
- **`AGENTS.md`:** a link was refused before too, but only after it had been read.
- **History page:** `test_tool_of_the_shown_repository_is_not_run` puts a `standards.py` in
  three places of the shown repository; none of them runs.
- **For the next `standards-architecture` and `standards-authoring`:** the rows on information
  disclosure and on the history page can become `met`. The evidence is in `InstallTest` (tests
  with `linked`) and in the test above.
- **Not covered:** a link that changes between the check and the reading.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-48, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.
