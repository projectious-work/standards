# RM-56 Aleph Alpha in the list of compared model providers

## 2026-12-25 Implementation

- **Scope:** one name in `standards/model-routing.toml`. Specification:
  `standards-model-routing@v4`.
- **Name:** Aleph Alpha and Cohere completed their
  [combination](https://cohere.com/blog/cohere-and-aleph-alpha-complete-business-combination)
  in December 2026 and use the name Cohere. The models still stand under
  [Aleph Alpha](https://huggingface.co/Aleph-Alpha), so the list has this name. Look at it
  again in the review of the list before the next release (`MRT-018`).
- **No values yet:** `models.toml` of this repository is not refreshed here. On 2026-12-25
  the provider published no token price. Its
  [model card](https://huggingface.co/Aleph-Alpha/Bienenelfe-1.1) names Terminal-Bench 2.1,
  not 4.1 as used here, and has no score for the other benchmarks of `models.toml` in the
  version used here.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-56, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
