# RM-37 Design procedure from brief to review

## 2026-12-25 Implementation

- **Scope:** `UID-041` to `UID-043` and the section `Design procedure` of the
  user-interface standard. No code and no specification changes.
- **Recommendation, not duty:** the rules use SHOULD, so the release can stay a minor
  version. The duties behind the steps (`UID-029`, `UID-037` to `UID-040`, and
  `SDD-013`) apply as before.
- **No new skill:** `s-ui-design` carries the procedure. In its description "design
  procedure" takes the place of "prohibited patterns", so the always-on text keeps
  its size. The section, the briefing, and the rules on prohibited patterns stay.
- **Number of variants:** stays with `SDD-013`, so that there is one owner.
- **Why several variants before refining one:** in a
  [study with 33 participants](https://hci.stanford.edu/publications/2010/parallel-prototyping/ParallelPrototyping2010-submitted.pdf)
  (cited), banner ads drafted in parallel got better click rates and expert ratings
  than ads drafted one after the other. The participants were mostly novices, and the
  task was one ad. Whether it holds for interfaces drafted by agents is inferred.
- **Overlap with RM-47:** the review page for contracts can show the drafts of steps 4
  and 5, because both use the folder `design/`.
- **Known gap:** nobody has used the procedure for a product yet. The first view
  designed with it should show whether step 4 is worth its effort for small views.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-37, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
