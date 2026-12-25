# standards-git-graph: requirements (feature, v1)

Normative, *EARS* style. IDs `STG-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v10` (`STA-NNN`). Terms of the basis apply. Additional terms: **script** =
`git-graph.py`; **page** = the HTML file it writes; **number** = `n` in a title that ends in `(#n)`, with at
most nine digits and without leading zeros; **head** = the commit that the reference `refs/pull/<n>/head` names; **loaded** = selected by
the options of the script and within `--max-commits`; **squash merge** = a commit that is linked under
`STG-001` to `STG-005`. `interfaces.toml` holds the references, marks, and texts; this file cites their `id`s.
This version covers the squash merges only. The rest of the page has no specification and stays as it is.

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
  line `mark.line`. The line SHALL differ from the line to a parent by more than color.
- **STG-008** Each commit SHALL stand above its parents, and each squash merge above its head.
- **STG-009** A head SHALL carry the badge `mark.badge`, also when no squash merge belongs to it. The filter
  by branch or tag SHALL offer it.
- **STG-010** The legend SHALL explain the mark and the line.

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
  the dark appearance and at a width of 360 CSS pixels without cut-off text in the details. The buttons SHALL
  work with the keyboard.

## Security and data

- **Surfaces and trust boundaries:** one new input, the references `refs/pull/<n>/head` and their commits.
  Anyone who may open a pull request writes them, so titles, authors, and numbers are untrusted text. The page
  is opened in a browser.
- **STG-016** The script SHALL open no network connection, also in a partial clone, where git would fetch
  missing files by itself, and change nothing in the repository. A changelog missing for this reason SHALL
  count as absent. The script SHALL escape the new text for its place in the page, whose Content Security
  Policy SHALL stay as strict as before: only its own script and style sheet, by hash.
- **STRIDE:** spoofing: a title can name the number of another pull request. A title in a pull request creates
  no link (`STG-003`). A title on a branch can, also when the pull request with its number is opened later by
  someone else; the page shows title and commits, so a reader can see it. Tampering,
  repudiation: nothing is changed. Information disclosure: the page now also holds the commits of pull
  requests that the user fetched, which can contain more than the main line; it has the class of the
  repository. Denial of service: `--max-commits` limits the number of commits, `STG-005` ends every cycle.
  Elevation of privilege: no content is run.
- **Data:** names of authors and texts of commits, as before; the script stores them only in the page. Whoever
  saved a page deletes it when it is no longer needed.
- **Secrets, authentication, authorization:** none; `git fetch` uses the access the user already has.
- **Cryptography:** SHA-256 for the hashes of the Content Security Policy, as before.
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no connection); `SEC-` rules on sessions and CORS (no
  server); `OPS-` rules (no deployed instance).
