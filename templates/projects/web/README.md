# starter-app

A static page that lists tasks with their due time. Open `site/index.html` in a browser.

The programs for the checks need Node.js and pnpm:

```sh
pnpm install --frozen-lockfile
sh scripts/install-browser.sh
```

`package.json` names the version of pnpm, and an older pnpm switches to it by itself. On macOS, pnpm 10 does so only
from 10.34.5 on.

Checks while you work: `sh scripts/check.sh`. They open the page in a browser, narrow and wide, in light and dark.
Where Playwright cannot download a browser, `CHROMIUM_PATH` names an installed Chromium.

Before a merge, commit and run the checks that `standards.toml` asks for; their proof goes into the pull request:

```sh
scripts/check merge > ../proof.txt
```

`git config core.hooksPath .githooks` lets each push of this clone search for credentials.

## Replace the example

This project started from a template. It is a small working page; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. Change the title, the description, and the content of `site/index.html`.
3. Change the custom properties at the start of `site/style.css` to your colors.
4. Change what `tests/page.spec.js` expects on the page.
5. Change the text above and `AGENTS.md`.
6. Before the first release, add to `scripts/check` how to run `dependencies` (known vulnerabilities and licences)
   and `build`. Until then, `scripts/check release` fails.
7. Delete this section.
