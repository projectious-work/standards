# AGENTS.md

Static page in HTML and CSS without a build. `README.md` says how to open it.

- `site/` holds everything that is served. It loads nothing from another host.
- Colors and distances are custom properties at the start of `site/style.css`; each color has a value for light and dark.
- A new page gets its line in `pages` of `tests/page.spec.js`, which checks accessibility and scrolling.
- `sh scripts/check.sh` passes before every merge.
