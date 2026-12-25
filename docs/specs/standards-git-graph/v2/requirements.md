# standards-git-graph: requirements (feature, v2)

Normative, *EARS* style. IDs `STG-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v12` (`STA-NNN`). Terms of the basis apply. Additional terms: **script** =
`git-graph.py`; **page** = the HTML file it writes; **number** = `n` in a title that ends in `(#n)`, with at
most nine digits and without leading zeros; **head** = the commit that the reference `refs/pull/<n>/head` names; **loaded** = selected by
the options of the script and within `--max-commits`; **squash merge** = a commit that is linked under
`STG-001` to `STG-005`; **theme** = the file of colors, typefaces, corners, and logo that applies to the shown
repository (`STA-071`); **main line** = the commits that are reached from one tip by following the first parent only; the tip is that
of `main`, else `master`, else `HEAD`, and `STG-021` says which of two copies counts; **narrow** = at most 760 CSS pixels wide. `interfaces.toml` holds the references, marks, and texts; this file cites their `id`s.
This version covers the squash merges and the look of the page. Filters, the lists of releases and
specifications, and the options have no specification and stay as they are.

## Link

- **STG-001** The script SHALL link a commit to a pull request only if the commit has exactly one parent and
  its title ends in a number.
- **STG-002** The script SHALL link such a commit to the head of its number if the reference exists and the
  head is loaded. Other references below `refs/pull/` SHALL be ignored for links and badges.
- **STG-003** The script SHALL NOT link a commit to a head if one of them is reachable from the other. It
  SHALL NOT link a commit that is reachable only from heads: with `--branch` the commit SHALL be selected by
  one of these branches, otherwise it SHALL be reachable from a branch, a tag, or `HEAD`.
- **STG-004** If several commits with the same number remain after `STG-001` to `STG-003`, the script SHALL
  link only one of them. It SHALL prefer first a commit that is not marked as a cherry-pick
  (`git cherry-pick -x`), then one whose commit time is not before that of the head, then the oldest by commit
  time.
- **STG-005** If links form a cycle together with the parents of the commits, the script SHALL drop the links
  that lie on a cycle or between two cycles, and only these. Every commit SHALL still appear once.
- **STG-006** When `--branch` is given, the script SHALL also load the commits of the pull requests whose
  number a commit of these branches has, and no others. The commits of pull requests SHALL count towards
  `--max-commits`, so fewer commits of the branches can appear.

## History

- **STG-007** The page SHALL show a squash merge with the mark `mark.squash` and connect it to the head by the
  line `mark.line`, which has the color of other branches. The line SHALL differ from the line to a parent by more than color.
- **STG-008** Each commit SHALL stand above its parents, and each squash merge above its head.
- **STG-009** A head SHALL carry the badge `mark.badge`, also when no squash merge belongs to it. The filter
  by branch or tag SHALL offer it.
- **STG-010** The legend SHALL show each mark and each kind of line of the graph as a drawing with its text
  (`text.legend`), in the colors of the graph.

## Look

- **STG-019** The page SHALL take its colors, typefaces, corners, and logo from the theme only. The end of the page
  SHALL name the theme and its digest (`text.look`).
- **STG-020** The graph SHALL use two colors: one for the main line, one for all other commits and lines. Whatever a
  color says SHALL also be shown by the mark, the place, or a text.
- **STG-021** The main line SHALL keep its place and its color from the first to the last row. If a repository has
  the branch both locally and as `origin/<name>`, the tip of `origin/<name>` SHALL count if it contains the local one
  in its line, else the local one, so that the line never splits. The main line SHALL be the same with `--branch`,
  also if its tip is not loaded.
- **STG-022** On a narrow page each commit SHALL have two lines: badges and title, then hash and date. The filters
  SHALL be folded behind one line (`text.filter`), and the graph
  SHALL be at most 120 CSS pixels wide, with lanes closer together if there are many; on a wider page they SHALL always be open.
- **STG-023** The heading SHALL say what the page answers (`text.title`). The help on keys and selection SHALL
  stand folded below the legend.
- **STG-024** The script SHALL write no page and exit 1 with `error.no-tool` if `standards.py` is missing beside it,
  `error.tool` if that file does not run or lacks the API of `STA-074`, `error.settings` if `theme.file` cannot be read
  from an existing `standards.toml`, `error.theme` if the theme has an error, and `error.no-theme` if neither the
  repository nor the bundle has one.

## Details of a commit

- **STG-011** The details of a squash merge SHALL show the number and the commits that are reachable from the
  head but not from the parent of the squash merge, with their count, newest first by
  commit time. Each SHALL have its short
  hash, title, author, and date, and a button that leads to its row.
- **STG-012** Above the limit `limit.list` the details SHALL list the newest commits up to the limit and say
  how many more there are.
- **STG-013** If the parent of the squash merge or a parent of a listed commit is not loaded, or a listed
  commit is the first one of a shallow clone, the details SHALL show `text.incomplete`.
- **STG-014** The details of a head SHALL lead to each of its squash merges. There are several if two pull
  requests have the same head, for example for `main` and an `lts/*` line.

## Without the commits

- **STG-015** If a commit has one parent and a number, but the reference does not exist, the page SHALL show
  `text.fetch` with the count of such commits, and `text.no-pull` in the details of each. If the reference
  exists but its head is not loaded, the details SHALL show `text.not-loaded`. In both cases the commit SHALL
  keep the mark it had before.

## Quality

- **STG-017** Performance efficiency: linking and arranging 5,000 squash merges with one commit each SHALL
  take at most 10 seconds on a computer that is at most five years old, whatever the order of the commits,
  with up to 500 branches side by side.
- **STG-018** Usability: everything of `STG-007` and `STG-011` to `STG-015` SHALL be readable in the light and
  the dark appearance and at a width of 320 CSS pixels without cut-off text in the details, and the page SHALL NOT
  scroll sideways there. Text and marks SHALL reach the contrast of *WCAG 2.2* AA in every theme that passes the
  check, also in a selected row. The buttons SHALL
  work with the keyboard.

## Security and data

- **Surfaces and trust boundaries:** two inputs besides the history. First, the theme that `standards.toml` of the shown repository
  names; the module `theme` accepts values of a fixed form only (`STA-068`). Second, the references `refs/pull/<n>/head` and their commits.
  Anyone who may open a pull request writes them, so titles, authors, and numbers are untrusted text. The page
  is opened in a browser.
- **STG-016** The script SHALL NOT contact the host. It SHALL change no reference and no file except its output.
  In a partial clone git can still fetch missing files by itself, as before. The script SHALL escape the new text
  for its place in the page, and characters that cannot be printed in a message, whose Content Security Policy SHALL allow only its own script and its two style
  sheets, by hash. Typefaces and images SHALL be allowed only as data inside the page, and only if the theme has
  them.
- **STRIDE:** spoofing: a title can name the number of another pull request. A title in a pull request creates
  no link (`STG-003`). A title on a branch can, also when the pull request with its number is opened later by
  someone else; the page shows title and commits, so a reader can see it. Tampering,
  repudiation: nothing is changed. Information disclosure: the page now also holds the commits of pull
  requests that the user fetched, which can contain more than the main line; it has the class of the
  repository. Denial of service: `--max-commits` limits the number of commits, `STG-005` ends every cycle.
  Elevation of privilege: no content is run; the script loads `standards.py` only from its own
  directory (`STA-074`).
- **Data:** names of authors and texts of commits, as before; the script stores them only in the page. Whoever
  saved a page deletes it when it is no longer needed.
- **Secrets, authentication, authorization:** none; `git fetch` uses the access the user already has.
- **Cryptography:** SHA-256 for the hashes of the Content Security Policy, as before.
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no connection of its own); `SEC-` rules on sessions and CORS (no
  server); `OPS-` rules (no deployed instance).
