# RM-60 Licence rules for several licences and embedded content

## 2026-12-25 Implementation

- **Scope:** `SSC-033` to `SSC-035`, new examples in `SSC-008` and `SSC-010`, and the
  mapping of ISO control 5.32.
- **Evidence:** the npm registry lists `robust-predicates` 3.0.3 as Unlicense,
  `graceful-fs` 4.2.12 as BlueOak-1.0.0, and `dompurify` 3.5.2 as
  `(MPL-2.0 OR Apache-2.0)`. In the SPDX list, Unlicense, BlueOak-1.0.0, and
  Unicode-DFS-2016 are approved by the Open Source Initiative; SSPL-1.0 and the CC-BY-NC
  licences are not.
- **Non-commercial licences:** they need owner approval and are not forbidden, because
  they restrict the field of use (`SSC-010`).
- **Version:** minor (`STD-020`). `SSC-033` states how the existing table is read;
  `SSC-034` and `SSC-035` are recommendations.
- **No tool check:** `standards.py` does not verify the rules.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-60, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
