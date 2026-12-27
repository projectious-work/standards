# RM-51 Git graph and model charts follow the rules for HTML pages

## 2026-12-25 Implementation

- **Scope:** `scripts/git-graph.py` 1.2.0 and `standards.py model-charts`.
  Specifications: `standards-architecture@v12`, `standards-git-graph@v2`,
  `standards-model-routing@v3`.
- **One reader of the theme:** the git graph loads the `standards.py` beside it. A second
  reader in the script was rejected, because two would drift apart.
- **Two colors in the graph:** eight colors had no meaning. The main line comes from git
  itself, so it is right with `--branch` too, and when local and remote `main` differ.
- **Phone:** the first version pushed the history below the first screen; the filters are
  now folded there. With many branches side by side the lanes stand closer together.
- **Heading of the model page:** it is a count. Two models in the same first place are both
  named; the first version named only one.
- **Settings that cannot be read** gave the neutral look without a word. All three commands
  that make pages now stop.
- **Trial:** both pages were checked with axe and for sideways scrolling at 320, 390, and
  1,440 pixels, light and dark, with the neutral theme and with one that has a logo and
  typefaces. A test compares the values in the charts under two themes.
- **Review:** two rounds by independent agents found 21 and 7 points, all settled. Not read
  again: the last repairs. A grid rule among them hid the dates on a phone; the
  screenshot showed it, the automatic checks did not.
- **Not covered:** other browsers than Chromium.

## 2026-12-27 Released in v5.1.0

- **Roadmap item:** RM-51, released in v5.1.0 (release commit 4cd59d4).
- **Checks on the release content:** 697 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, v4.2.0, and v5.0.0. The
  published tag was cloned, installed in an empty repository, and checked.
