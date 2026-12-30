# RM-73 Closer checks of Python code and refactorings

## 2026-12-28 Rules

- **Scope:** `LNG-PY-020` to `LNG-PY-022`, `REF-015`, `REF-016`, `VER-053`, all
  recommendations or starting values; `LNG-PY-005` has three more rules.
- **Limit 10 for `C901`:** tried with Ruff 0.16.9 on the source of the standards tool
  (680 functions) and on httpx 0.28.1, starlette 1.11.2, structlog 26.1.0, and typer
  0.21.0 (1,495 functions). A limit of 10 reports 27 and 35 functions, a limit of 5, as in
  the article, 125 and 112. Ten is also the default of Ruff.
- **Left out, `ERA001` (commented-out code):** in the four packages 13 of 24 reports were
  wrong, such as usage examples and the parts of an address in comments. The smell is in
  `REF-016` for the review instead.
- **Left out, `warn_unreachable` of mypy:** it also reports guards that a library keeps on
  purpose for callers without types, and an agent might delete them.
- **`pickle` is not banned:** the guide avoids it only for data from outside, and Ruff's
  `S301` already reports the loading.
- **Smells:** the list follows the article, in our own words and without its point on loops
  that could be comprehensions, which is a matter of style. No measurement shows its
  effect yet.
- **The standards tool itself** has no Ruff configuration and is not changed here.

## 2026-12-29 Released in v5.3.0

- **Roadmap item:** RM-73, released in v5.3.0 (release commit d259a56).
- **Checks on the release content:** 885 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  and v5.2.0. The published tag was cloned, installed in an empty repository, and checked.

## 2026-12-30 Ruff for the standards tool

- **Set up:** `ruff.toml`, run by `lint` in `scripts/check` with uv, in the version that the file
  names (0.17.8, as in the Python template; MIT). uv downloads it the first time.
- **Smaller set than `LNG-PY-005`:** `E`, `W`, `F`, `B`, `BLE`, `S`, `ASYNC`, `DTZ`, `PLE`, and `TID251`,
  without what only judges layout. The full set reports about 8,000 places, most of them missing type
  hints and docstrings, and `ruff format` would change 159 files. The configuration wins (`LNG-008`).
- **Left out for now:** `B905` (`zip()` without `strict`, 40 places) and `C901` (40 functions over 10).
- **Found and fixed:** six unused imports, one unused variable, and functions in loops that use a
  variable of the loop; none of them led to a wrong result. By hand, because Ruff does not
  see them: two unused constants, and a regular expression in `scripts/tests/style_briefs.py` that
  took 12 seconds for 2,000 empty lines and now takes less than a millisecond.
