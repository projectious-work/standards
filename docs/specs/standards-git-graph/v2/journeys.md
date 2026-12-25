# standards-git-graph: acceptance journeys (feature, v2)

Each journey is observable and cites requirement IDs; texts are in `interfaces.toml`.

## G1 See what a squash merge consists of

1. In a repository with two squash merges whose pull requests were fetched, create the page: both are squares
   above their branches, each with one dashed line to the badge `pull/<n>` (`STG-001`, `STG-002`, `STG-007`,
   `STG-008`, `STG-009`).
2. Open the first squash merge: the details list exactly the commits of its branch, newest first (`STG-011`).
3. Press the button of a commit: its row has the focus. Open the head: it leads back (`STG-011`, `STG-014`).
4. Read the legend: it shows each mark and each kind of line as a drawing with its text (`STG-010`).

## G2 Only one branch

1. Create the page with `--branch main` while another pull request is open: the squash merges have their
   branches, the open pull request is missing (`STG-006`).

## G3 Commits not fetched

1. Create the page without the references: no square, no dashed line; the note names the count and the command,
   the details of the commit name the number (`STG-015`).
2. Fetch and create the page again: the branches are there, and the note no longer counts their squash merges.
   It stays for numbers of tickets (`STG-015`, `STG-007`).
3. With `--max-commits 1` the squash merge is loaded and its head is not: no link, and the details say so
   (`STG-002`, `STG-015`).

## G4 Numbers that mean something else

1. These are not linked: a commit inside the pull request it names, a commit made after its pull request was
   already contained, a number in the middle of the title, a merge commit (`STG-001`, `STG-003`).
2. A cherry-pick keeps the number of the squash merge: only the squash merge is linked (`STG-004`).
3. The number also stands in the title of a commit of the branch, of an older commit on `main`, of a commit in
   another open pull request, and of a cherry-pick without a mark: only the squash merge is linked
   (`STG-003`, `STG-004`).
4. Two commits name each other's pull request in a circle: the page shows every commit once, without these
   two links and with all others (`STG-005`).
5. `refs/pull/<n>/merge` exists: it creates neither link nor badge (`STG-002`). A number with
   5,000 digits is no number (`STG-001`).

## G5 Limits

1. A pull request with 101 commits: 100 are listed, the text names one more (`STG-012`).
2. History cut off by `--max-commits` or by a shallow clone: the list says that it can hold commits from before
   the branch (`STG-013`).
3. 5,000 squash merges are linked and arranged within the time limit: main line first, branches first, and
   beside a long line that was never merged (`STG-017`).
4. A title with HTML in a pull request appears as text; nothing is loaded or run, and `git status` and the
   references are unchanged (`STG-016`).
5. Look at the page in both appearances and at 320 CSS pixels, and use the buttons with the keyboard
   (`STG-018`).

## G6 The look

1. Create the page for a repository without a theme: it has the neutral look. Name a theme with a typeface and a logo
   in `standards.toml`: the page has its colors, its typeface, and the logo, the same content, and names the theme and
   its digest at the end (`STG-019`).
2. A repository with two branches side by side, whose local `main` is behind `origin/main`: the commits up to
   `origin/main` stand in one line and one color, everything else has the other color. If both have commits of their
   own, only those of the local `main` have the first color. With `--branch side`, the commits that `side` shares with
   `main` keep it (`STG-020`, `STG-021`).
3. Open the page at 320 and 390 CSS pixels: two lines for each commit, the filters behind one line, nothing scrolls
   sideways, also with a wide logo and with 25 lines side by side. Widen the window: the filters are open (`STG-018`, `STG-022`).
4. Read the heading, and open the help (`STG-023`).
5. Copy the script alone into another directory: exit 1 `error.no-tool`, no page. A theme with too little contrast:
   `error.theme`, no page. A `standards.py` of another release: `error.tool`; settings that are not TOML:
   `error.settings`; script and tool without `standards/`: `error.no-theme`. A control character in the name of the
   theme appears escaped (`STG-016`, `STG-024`).

## Verification

| Requirements | Method | Proof |
|---|---|---|
| `STG-001` to `STG-005` | test | Unit tests of the script; G1, G4 |
| `STG-006` | test | Unit tests of the script; G2 |
| `STG-007` to `STG-009` | test | Unit tests of the script; G1 |
| `STG-010` | test, demonstration | Unit test of the page; G1 in a browser |
| `STG-014` | demonstration | G1 in a browser |
| `STG-011`, `STG-013` | test, demonstration | Unit test of the list with Node.js; G1, G5 in a browser |
| `STG-012` | demonstration | G5 in a browser |
| `STG-015` | test, demonstration | Unit tests of the script; G3 in a browser |
| `STG-016` | test, inspection | Unit tests of the page; G5; review of the code |
| `STG-017` | test | Unit test with 5,000 squash merges |
| `STG-018` | demonstration | G5 and G6 in a browser, with a contrast check of both appearances |
| `STG-019`, `STG-021`, `STG-024` | test | Unit tests of the script; G6 |
| `STG-020`, `STG-023` | test, demonstration | Unit tests of the page; G6 in a browser |
| `STG-022` | demonstration | G6 in a browser |
