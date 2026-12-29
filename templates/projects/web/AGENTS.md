# AGENTS.md

Static page in HTML and CSS without a build. `README.md` says how to open it.

- `site/` holds everything that is served. It loads nothing from another host.
- Colors and distances are custom properties at the start of `site/style.css`; each color has a value for light and dark.
- `tests/page.spec.js` checks accessibility and scrolling of every page below `site/`.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
