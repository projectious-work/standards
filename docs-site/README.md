# Documentation site

The source of <https://projectious-work.github.io/standards/>. The look comes from the projectious.work theme
[`brand-theme-hugo-vanilla`](https://github.com/projectious-work/brand-theme-hugo-vanilla), a Hugo module pinned in
`go.mod`.

## Tools

- Hugo 0.158.0 or newer (tested with 0.172.4); the extended edition is not needed
- Go 1.22 or newer, with which Hugo fetches the theme
- Node.js 22 or newer and pnpm, for Tailwind CSS

## Commands

```sh
scripts/docs-site.py serve              # live preview on http://localhost:1317/standards/
scripts/docs-site.py build              # production build into docs-site/public/
scripts/docs-site.py check              # build, then check pages and links
scripts/docs-site.py check --external   # also ask other hosts
```

`check` compares links to a release with its tag. Run `git fetch --tags origin` if a tag is missing.

## Where a page comes from

| Pages | Source |
|---|---|
| Home, `docs/` | `content/` |
| `rules/` | `../standards/**/*.md`, through `content/rules/_content.gotmpl` |
| `changelog/v*` | `../CHANGELOG.md`, through `content/changelog/_content.gotmpl` |
| `docs/roadmap/` | `../roadmap.yaml` |
| The version | The newest release in `../CHANGELOG.md` |

Write only about released behavior. Link to a page by its file, such as `[Upgrade](guides/upgrade.md)`; a broken link
fails the build.

## Publish

GitHub Pages serves the root of the branch `gh-pages`. A maintainer publishes after each release, and after a merge that
changes the pages:

```sh
scripts/docs-site.py deploy --dry-run   # builds the commit of HEAD, pushes nothing
scripts/docs-site.py deploy             # publishes origin/main
```

The command takes the standards and the changelog from the tag of the newest release and the rest from `origin/main`, in
a clean checkout of its own. It adds one commit to `gh-pages` and never force-pushes. To go back, publish an older state
with `git push origin <older commit of gh-pages>:refs/heads/gh-pages --force`; that needs the owner. Never edit the
branch by hand.

## Update the theme

1. Read the [changelog of the theme](https://github.com/projectious-work/brand-theme-hugo-vanilla/blob/main/CHANGELOG.md).
2. In `docs-site/`, run `hugo mod get github.com/projectious-work/brand-theme-hugo-vanilla@<version>`, then
   `hugo mod tidy`.
3. Run `scripts/docs-site.py check` and look at the home page, a guide, and a standard in light and dark.

The two icons in `assets/icons/` are from [Tabler Icons](https://tabler.io/icons) (MIT). The logo belongs to
[projectious.work](https://projectious-work.github.io/brand/) and is not under the licence of the text.
