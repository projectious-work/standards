# RM-82 Public documentation of the standards

## 2026-12-31 Site, README, and community files

- **Origin:** a question of the owner whether this repository follows its own rules. It did not:
  no documentation site (`DOC-018`), no `CONTRIBUTING.md`, `SECURITY.md`, or `CODE_OF_CONDUCT.md`
  (`DOC-019`, `DOC-020`, `DOC-022`), a README without most parts of `DOC-042`, and an About panel
  that pointed to the company homepage (`DOC-029`). No exception was recorded, and the releases up to
  v5.5.0 did not note the gap (`DOC-081`).
- **One source for each fact:** the pages of the standards, the releases, and the roadmap are made
  from `standards/`, `CHANGELOG.md`, and `roadmap.yaml` during the build. Nothing is copied.
- **Only released rules:** `scripts/docs-site.py deploy` takes `standards/` and `CHANGELOG.md` from the
  tag of the newest release, so that `main` can move on without showing unreleased rules (`DOC-065`).
- **pnpm instead of npm,** which the other sites use, because `scripts/check-packages.py` already
  reads its lockfile and it can wait for new versions (`SSC-031`).
- **Not built:** versioned documentation (`DOC-064`), because only the latest release gets fixes; a
  read-only MCP server (`AIA-018`, a recommendation), stated in the README; `llms-full.txt`.
- **Search:** the theme indexes the first 2,000 letters of a page. The site adds the IDs of the rules
  that a standard defines (`docs-site/layouts/index.searchindex.json`).
