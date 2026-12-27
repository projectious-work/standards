# RM-55 Parts of the approval page that the reader operates

## 2026-12-25 Implementation

- **Scope:** prototype, switches, texts and values, and order of work on the page of
  `spec-page`, the option `--hosted`, `SPL-069` to `SPL-073`, and `SDD-060`.
  Specifications: `standards-architecture@v13`, `standards-contract-review@v3` and `v4`.
- **One script:** the page has one fixed script of the tool; a contract gives it data only.
  The program of a prototype is the exception and runs in a sandboxed frame.
- **The frame alone was not enough:** sandbox and Content Security Policy stop neither
  WebRTC nor, after a click, writing to the clipboard. A prefix in the same script element
  as the program removes both. A first version used the name `Document`, which a program can
  redeclare above it. The prefix of `v3` read `document.__proto__`: the review of the code
  showed that an image named `__proto__` hides this property, and that the prefix then
  removed nothing. `v4` asks the getter of the browser. Both ways, also in a frame inside
  the frame, are now among the pages of `scripts/tests/browser/`.
- **A listed hash allows an address:** the second review showed that a script from any
  address is requested if it is announced with a hash that the policy lists, which the
  program can read. Chromium, Firefox, and WebKitGTK did so. A second policy without a hash
  stops it in all three (`v4`).
- **Known gap:** Firefox and WebKit open an empty connection for `preconnect`, Firefox
  looks up the name of a link, and WebKit sends a report on a policy that the program adds.
  The page says so, and the reviewer reads the program.
- **Acceptance tests:** a second agent wrote them from the specification only; all 45 failed
  first. Two were corrected afterwards. An empty column reads `nothing` in the text of the
  choices: `v3` could be read both ways, the word is clearer, and `v4` says so.
  One browser check split a text at a name that its own fixture repeats.
- **Review:** an independent agent found 13 points in the code, two of them serious, the
  prefix above, and a traceback for a frozen version whose prototype lacks a field. One is
  left: HTML of a prototype that ends in an open comment or `textarea` swallows its program.
  Its author sees this at once, because *Start* shows nothing that works.
- **Trial in browsers:** the finished page was operated in Chromium, Firefox 140, and
  WebKitGTK 2.52: start and stop, switch, slider by key, text, arrows, list, copy, and back
  to the proposal. Not covered: Safari itself, mobile browsers, and a real screen reader.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-55, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
