# standards-authoring: requirements (feature, v4)

Normative, *EARS* style. IDs `SAU-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v6` (`STA-NNN`); `overview.md` traces every `STA` to the requirements below.
Terms of the basis apply (source mode, consumer mode, manifest, placeholder, kind). Additional
terms: **repo** = a source-mode standards repository, or a copy of one made for a test; **bundle
root** = `<repo>/standards/`; **finding** = one line `error: <file>[:<line>]: <cause>; fix: <action>`
on stdout; **open item** = one line `warning: open item: <file>:<line>: <question>` on stderr;
**usage error** = exit 2, a line `error: <cause>` last on stderr; **cause phrase** = the fixed text in
`interfaces.toml` (`[[message]]`) that a finding contains. Check ids (`lint.*`) name findings in this
specification; the printed line carries the cause phrase, not the id. `interfaces.toml` holds every
command line, option, exit code, file path, message, and fixture value; this file cites its `id`s.
Tests run offline, in a temporary copy of the repository, with
`python3 -m unittest discover -s scripts/tests` (`SAU-076`).

Exit codes of every command: 0 success, 1 failed check or operational error, 2 usage error.

## Context and delivery

- **SAU-001** The feature SHALL be delivered in one release of the standards. Every change SHALL
  have an entry under `## [Unreleased]` in `CHANGELOG.md` (`SAU-074`). This specification changes
  no requirement of `standards@v2` or `standards-architecture@v6`.
- **SAU-002** `scripts/standards.py` SHALL remain one file that imports only Python 3.11 standard
  library modules, opens no network connection, and starts no process other than `git`. Accept: an
  AST scan of the file finds no import outside `sys.stdlib_module_names` and none of `socket`,
  `urllib`, `http`, `ftplib`, `smtplib`, `ssl`; no call to `eval`, `exec`, or `pickle`; every
  `subprocess` call passes an argument list, no `shell=True`, and `timeout=300`, and sits in `git()`;
  with `subprocess.run` and `subprocess.Popen` replaced by a function that raises, `new-standard` and
  `new-bundle` complete with exit 0.
- **SAU-003** The tool SHALL select consumer mode exactly when `lock.json` is beside the script.
  The commands per mode SHALL be as `interfaces.toml` `[[mode]]` lists. In consumer mode,
  `install`, `new-standard`, and `new-bundle` SHALL exit 2 and write nothing; in source mode,
  `check` SHALL exit 2 and write nothing. `--help` SHALL list `new-standard` and `new-bundle` in
  source mode only. Accept: the scripts copied to a directory with and without a `lock.json` give
  the exit codes of the table; the usage text of `--help` contains `new-standard` in source mode
  and not in consumer mode.
- **SAU-004** Given the same arguments, the same files, and the same git state, every command SHALL
  write byte-identical files, in UTF-8 with LF line ends and one final newline. Generated text
  SHALL contain no date, time, random value, absolute path, or locale-dependent string. Accept:
  running `new-standard` and `new-bundle` twice into two copies and comparing with `diff -r`
  shows no difference; the same under `LC_ALL=C` and `LC_ALL=de_DE.UTF-8`; no generated file
  matches `\d{4}-\d{2}-\d{2}` (except dates in the `CHANGELOG.md` of the source repository) or the
  absolute path of the test directory.
- **SAU-005** `standards.py` SHALL contain no value defined by the manifest: no skill name,
  skill description, company name, marker text, repository URL, or catalog URL. The only
  occurrences of the text `projectious`, in any letter case, SHALL be in the leading comment lines
  that start with `# SPDX-` or `# Copyright`. Accept: for each `name` and `description` of the
  company manifest, for `COMPANY_STANDARDS`, for the `bundle.source` value, and for the
  `anchors.catalog` value, `grep -F` finds no match in `scripts/standards.py`; `grep -ic
  projectious` counts only those comment lines.
- **SAU-006** Every finding SHALL be printed on stdout as `error: <file>[:<line>]: <cause>; fix:
  <action>`, every warning on stderr as `warning: ...`; a failed check or operational error SHALL
  exit 1 and a usage error SHALL exit 2. Accept: for every case in `interfaces.toml` `[[case]]`,
  stdout lines starting with `error:` match the regular expression
  `^error: [^\n]+; fix: [^\n]+$`, the exit code is the one listed, and `<file>` is a path
  relative to the repository root, never absolute.

## Bundle manifest

- **SAU-007** The bundle SHALL contain `standards/bundle.toml`, a TOML file with the tables and
  keys of `interfaces.toml` `[[format]] id = "bundle-manifest"`. The tool SHALL read every value listed
  there only from this file. Accept: replacing a value in the manifest (for example
  `bundle.marker`) changes the generated `AGENTS.md` block markers accordingly, with no edit of
  `standards.py`.
- **SAU-008** The bundle SHALL contain `standards/schemas/bundle-v1.schema.json`, and the tool
  SHALL validate the manifest against it with its own validator (`validate`) before any other use.
  If the manifest is invalid, the tool SHALL exit 1 and print a finding whose `<file>` is
  `standards/bundle.toml`, whose `<cause>` starts with the key path (`bundle.name`,
  `limits.always_on_words`, `skill[2].name`, `on_demand.<skill>[0]`), and that contains the cause
  phrase of the rule. Accept: each row of `interfaces.toml` `[[manifest_case]]` (invalid manifest
  and expected key path) fails as listed, and the valid company manifest passes. Unknown keys
  SHALL be rejected.
- **SAU-009** The commands `sync`, `sync --check`, `new-standard`, `install`, and `check` SHALL
  read the manifest; `check-specs`, `--help`, and `--version` SHALL NOT. If `standards/bundle.toml`
  is missing, the first four SHALL exit 1 with the cause phrase `file not found`. Accept: with the
  manifest deleted, `check-specs` exits 0 on a valid tree and `sync --check` exits 1.
- **SAU-010** Check `lint.manifest` SHALL fail with exit 1, one finding per cause, when: a skill or
  procedure name is duplicated; a name lacks the prefix `s-`; a listed file does not exist in the
  bundle root; an `on_demand` glob or an entry glob matches no file; a file is in two skill groups
  (a file MAY appear in a skill group and in one on-demand list, and in a procedure as its
  `file`). Accept: each cause of `interfaces.toml` `[[check]] id = "lint.manifest"` `causes`
  produces its cause phrase and no other finding.
- **SAU-011** The company manifest SHALL define: `bundle.name = "projectious-work"`,
  `bundle.title = "Company standards"`, `bundle.owner = "projectious.work"`, `bundle.source =
  "https://github.com/projectious-work/standards"`, `bundle.marker = "COMPANY_STANDARDS"`,
  `bundle.generator = "projectious-work/standards"`, the `anchors.catalog` of the standards
  `README.md` link today, the limits of `interfaces.toml` `[[format]] id = "bundle-manifest"`
  `company_limits`, the three always-on entries, the sixteen skill groups, the six procedures, and
  the on-demand lists that `scripts/standards.py` of release v3.0.0 holds as constants, plus the
  procedure `s-standard-design` (`SAU-018`). Accept: a test reads the manifest of release v3.0.0
  constants from `scripts/tests/golden/v3.0.0/bundle.toml` and compares every entry in order;
  the manifest has exactly 3 `[[always_on]]`, 16 `[[skill]]`, and 7 `[[procedure]]` tables.
- **SAU-012** The limits `description_words`, `briefing_words`, `long_briefing_words`,
  `long_briefing`, and `always_on_words` SHALL come from the manifest. Words SHALL be counted as
  whitespace-separated tokens, with `>` replaced by a space in briefings. Check
  `lint.always-on-size` SHALL fail when the words of the briefings of all `[[always_on]]` files plus
  the descriptions of all skills and procedures exceed `limits.always_on_words`; the finding SHALL
  carry the message of the catalog with the counted number and the limit. A description or briefing
  over its limit, or a description without the text `Not for`, SHALL fail with a finding whose
  `<file>` is `standards/bundle.toml` (descriptions) or the standard (briefings). Accept: with the
  company manifest the count is N; setting `always_on_words = N` exits 0 and `N - 1` exits 1 with
  `has N words` in the finding; a 41-word description fails.
- **SAU-013** `standards/bundle.toml` and `standards/schemas/bundle-v1.schema.json` SHALL be
  vendored by `install` to `.standards/bundle.toml` and `.standards/schemas/bundle-v1.schema.json`
  and listed with their SHA-256 in `lock.json` `files`. Consumer-mode commands SHALL read only the
  vendored copy and need no file outside the consumer repository. Accept: after `install`, the
  source checkout is renamed; `.standards/standards.py check` still exits 0; editing
  `.standards/bundle.toml` makes `check` exit 1 with a line `modified: .standards/bundle.toml`.
- **SAU-014** With the company manifest, `sync` SHALL produce the generated files and the
  `AGENTS.md` block of release v3.0.0, byte for byte, for the standards text of release v3.0.0.
  Every generated `SKILL.md` SHALL keep the marker `<!-- generated by standards.py` and the block
  SHALL keep its begin and end markers with the manifest `marker`. Accept: golden test: the
  `standards/` tree of tag `v3.0.0` (fixture `scripts/tests/golden/v3.0.0/`, files copied from the
  tag, with the manifest of `SAU-011`) is synced into a temporary directory in source and in
  consumer mode (version `v3.0.0`); the output equals the files that release v3.0.0 generated.
  For the current standards, every generated skill file whose standards did not change since v3.0.0
  is byte-identical in source mode.

## Meta-standard

- **SAU-015** `standards/standard-design.md` SHALL exist, with prefix `STD`, rule IDs from
  `STD-001`, one row `` | `standard-design.md` | `STD` | `` in the prefix table of
  `standards/README.md`, and exactly these `##` sections in this order: `Purpose and scope`,
  `Rule IDs`, `Normative language`, `Semantic Anchors`, `Agent briefings`, `One owner per topic`,
  `Lifecycle of a standard`, `Versions of the standards`, `Kinds of standards`, `Authoring a
  standard`, `Agent briefing`. Each section except the first and the last SHALL define at least one
  `STD` rule. Accept: a test lists the `##` headings and the rule IDs per section.
- **SAU-016** `standards/README.md` and `AGENTS.md` SHALL keep one-line pointers to
  `standard-design.md` and no meta-rule text. Accept: the `Conventions` and `Rule IDs` sections of
  `standards/README.md` contain, apart from the prefix table and the licence and installation
  lines, only lines that link `standard-design.md`; none of them contains the capitalised words
  MUST, SHALL, or SHOULD; the prefix table stays in `standards/README.md`. For `AGENTS.md` the
  owner reviews that outside the generated block it holds no definition of the rule-ID format,
  of RFC 2119 use, of anchors, or of briefing limits (review item, no test).
- **SAU-017** `standard-design.md` SHALL cite only rule IDs with the prefix `STD`, and SHALL
  contain no text `projectious` in any letter case, so that `new-bundle` copies it as-is. Its
  attribution line SHALL be the single line `Attribution: see ATTRIBUTION.md.`, directly below the
  title. Accept: `grep -ic projectious standards/standard-design.md` prints `0`; the references
  checked by `lint.rule-ids` in the file all start with `STD-`.
- **SAU-018** `standard-design.md` SHALL have the section `## Authoring a standard` with the
  subsection `### Procedure`, and the manifest SHALL declare the procedure skill `s-standard-design`
  for it, with the description of `interfaces.toml` `[[procedure_entry]]` (at most 40 words, with a
  `Not for` clause, naming no skill). After `sync`, `.agents/skills/s-standard-design/SKILL.md`
  SHALL exist, with the link `.claude/skills/s-standard-design`, and contain the text of
  `### Procedure`. The procedure SHALL be a numbered list of exactly five steps with the bold
  titles, in this order: `Brief or concept`, `Outline or architecture`, `Rules`, `Integrate`,
  `Verify` (STS-027, STA-014). Accept: the skill file contains the five titles in order; the description
  has at most 40 words; the always-on count with this skill is at most 1,100 (`SAU-072`).
- **SAU-019** Step `Brief or concept` SHALL begin with the idea and require: (1) search the ideas folder (`docs/ideas/` unless the
  repository's specification chain standard names another folder) for an idea behind the new
  standard, comparing titles and sources of all ideas; (2) when none exists, record one before any
  other step: a file `<YYYY-MM-DD>-<slug>.md` with the front matter fields `title`, `status:
  open`, `recorded`, `source` (`SAU-046` lists them); (3) before the brief is written, the idea SHALL be
  adopted: `status: adopted` and `roadmap` naming a roadmap item, because an adopted idea
  becomes a roadmap item before any specification or standard text exists; a `declined` or
  `superseded` idea stops the procedure; (4) the later steps cite the roadmap item. The step SHALL
  cite no rule ID other than `STD` IDs and SHALL NOT name a roadmap standard by ID. Accept: the
  skill text contains, in the first list item, the strings `ideas folder`, `docs/ideas/`,
  `status: open`, `adopted`, `roadmap`, and `before`; a test finds no `RMP-` text in the file.
- **SAU-020** A rule of `standard-design.md` SHALL require that a standard for a managed folder
  (a `layout`-kind standard) states the folder's path, its file-name pattern, its required
  fields, its lifecycle, and its validation, each in the section where the kind puts it
  (`SAU-027`). Accept: the rule exists, names the five items, and is cited by the `layout`
  template (`SAU-027`).
- **SAU-021** `standard-design.md` SHALL state the seven kinds with the required `##` sections of
  `interfaces.toml` `[[kind]]`, in a table of the columns `Kind`, `Required sections in order`,
  `Placement`; section titles SHALL match the catalog exactly. A standard of kind K SHALL start with
  `## Purpose and scope`, contain the sections in the order of the table, and end with `## Agent
  briefing`; additional `###` subsections are allowed anywhere, additional `##` sections between
  the required ones are allowed except before `## Purpose and scope` and after `## Agent briefing`
  (the standards `## Retired rules` and `## Former rule IDs` are allowed after it as today).
  Accept: a test parses the table and compares it with the catalog.
- **SAU-022** `standard-design.md` SHALL state the chain `idea → roadmap item → concept →
  architecture → feature or fix` and that a standard's procedure starts at the idea; and the
  rules for rule IDs, RFC 2119, anchors, briefings, one owner per topic, lifecycle, and semantic
  versioning that `standards/README.md` and the standards hold today, with their intent unchanged.
  Accept: each of the nine topics has a rule; `sync --check --base v3.0.0` reports no
  `lint.vanished-id` (`SAU-061`).

## Templates

- **SAU-023** The repository SHALL contain the seven files `templates/standards/practice.md`,
  `process.md`, `layout.md`, `interface.md`, `policy.md`, `always-on.md`, `language.md`. Accept:
  the directory lists exactly these seven files.
- **SAU-024** `templates/` SHALL NOT be vendored: `install` SHALL NOT copy it, `lock.json` SHALL
  list no path starting `templates/`, and `.standards/templates` SHALL NOT exist. Accept: after
  `install`, `.standards/templates` does not exist; in a consumer repository `new-standard` exits 2
  (`SAU-003`).
- **SAU-025** Each template SHALL contain, as `##` headings in this order, exactly the required
  sections of its kind (`SAU-021`), start with `# {{title}}`, and contain no variable but
  `{{title}}`, `{{prefix}}`, `{{file}}`. It SHALL define at least one rule `{{prefix}}-001` (kind
  `language`: `{{prefix}}-001` with prefix `LNG-<LANG>`), at least one `{{decide: ...}}`
  placeholder, and an `## Agent briefing` of at most six lines and 80 words. A kind that carries a
  Semantic-Anchors-style italic term SHALL carry the anchor line. Accept: a test checks each
  property for the seven files.
- **SAU-026** A template rendered with `--title "Sample"`, `--prefix XYZ` (kind `language`:
  `LNG-XY`), `--file sample.md` (kind `language`: `languages/xy.md`) into a copy of the repository
  SHALL pass every lint with exit 0 and open items only. Accept: for each kind, `new-standard` then
  `sync --check` exits 0 and prints at least one open item for the new file; `--release` exits 1.
- **SAU-027** The `layout` template SHALL contain, in `## Layout` the lines `Folder:` and `Required
  fields:` and `Lifecycle:`, in `## Names` the line `File-name pattern:`, and in `## Validation`
  the line `Checked by:`, each followed by a placeholder, and a rule that cites `STD` (`SAU-020`)
  by its ID. Accept: the five labels occur in the stated sections of the rendered file.

## new-standard

- **SAU-028** The command line SHALL be
  `python3 scripts/standards.py new-standard --file <name> --prefix <PFX> --kind <kind> --title
  <text> [--skill <name> | --on-demand <skill>]`, with option values in the next argument or after
  `=`. Missing `--file`, `--prefix`, `--kind`, or `--title`, a repeated option, an unknown option,
  an operand, both `--skill` and `--on-demand`, neither of them for a kind that needs one
  (`practice`, `process`, `layout`, `interface`, `policy`), or either of them for kind
  `always-on` or `language`, SHALL be a usage error (exit 2, nothing changed). A usage error
  SHALL take precedence over every finding of `SAU-029`. Accept: each `[[case]]` of `interfaces.toml`
  with `exit = 2` and command `new-standard`.
- **SAU-029** The tool SHALL change nothing, exit 1, and print one finding with the cause phrase
  of `interfaces.toml` `[[message]]` when: `standards/<name>` exists; the prefix is defined (a row of
  the README prefix table, or a rule ID `<PFX>-<nnn>` in any standard); the prefix does not match
  `[A-Z]{2,4}` (kind `language`: `LNG-[A-Z]{1,4}`); the kind is not one of the seven; the file is not
  a plain name `[a-z0-9-]+\.md` (kind `language`: `languages/[a-z0-9-]+\.md`, one directory level);
  the title is empty, has a line end, or has more than 80 characters; a `--skill` name lacks the
  prefix `s-`; the `--on-demand` skill is not a skill of the manifest; the manifest is invalid or
  missing (`SAU-008`, `SAU-009`). Accept: each `[[case]]` with command `new-standard` and
  `exit = 1`; the file tree and `git status --porcelain` are identical before and after.
- **SAU-030** On success the tool SHALL create `standards/<name>` with the text of
  `templates/standards/<kind>.md`, where each occurrence of `{{title}}`, `{{prefix}}`, `{{file}}`
  is replaced by the escaped value (`SAU-035`), once, left to right, and no replaced text is
  scanned again. For kind `language` the directory `standards/languages/` MAY be created. Accept:
  the created file equals the rendered template; a title containing the text `{{prefix}}` appears
  literally escaped in the file.
- **SAU-031** The tool SHALL insert the row `` | `<name>` | `<PFX>` | `` into the table of
  `standards/README.md` whose header row is `| File | Prefix |`, before the first existing row whose
  first cell, compared bytewise without backticks, sorts after `<name>`, else after the last row.
  The rest of the file SHALL stay byte-identical. For kind `language` the cell is `languages/<x>.md`.
  Accept: `release-notes.md` / `RLN` lands between the rows of `refactoring.md` and
  `repository-documentation.md`; `diff` shows exactly one added line.
- **SAU-032** The tool SHALL register the file in `standards/bundle.toml` as
  `interfaces.toml` `[[placement]]` states: kind `always-on`: a new `[[always_on]]` table with
  `heading` = the title and `file` = the name, appended after the last `[[always_on]]`; kind
  `language`: no change (the glob `languages/*.md` of `s-language-guides` covers it); other kinds
  with `--skill <name>`: the name appended to `files` of the existing `[[skill]]` of that name, or a
  new `[[skill]]` table appended after the last `[[skill]]`, with `files = ["<name>"]` and
  `description = "Draft: {{decide: description of skill <name>, with a Not for clause}}"`; with
  `--on-demand <skill>`: the name appended to the `on_demand.<skill>` list, which is created when
  absent. All other bytes of the manifest, comments included, SHALL stay identical. Accept: the
  `diff` of the manifest for each placement equals the golden diff in
  `interfaces.toml` `[[placement]] diff`.
- **SAU-033** The tool SHALL compute the new texts of the standard, the README, the manifest, and
  every generated file, validate the new manifest (`SAU-008`, `SAU-010`), and write only when all
  are valid; on any failure it SHALL write nothing. Accept: with a read-only `AGENTS.md`
  (permission denied on write) or a symlink at `.agents/skills/s-<new>`, the command exits 1 and
  `git status --porcelain` is unchanged.
- **SAU-034** After the files are written, the tool SHALL regenerate the views as `sync` does, so
  that `sync --check` exits 0 immediately afterwards, and SHALL print on stdout the lines
  `created: standards/<name>`, `registered: standards/README.md prefix <PFX>`,
  `registered: standards/bundle.toml <placement>`, the `write:` and `link:` lines of the
  regeneration, and the block `next steps:` of `interfaces.toml` `[[command]] id = "new-standard"`
  `stdout_success` (five numbered lines; a sixth for a new skill group). Accept: stdout of a
  successful run equals the golden output, exit 0; `sync --check` exits 0 and prints an open item
  for the new file; a second `sync` prints no `write:` line.
- **SAU-035** The tool SHALL replace the variables by plain string replacement and SHALL escape
  `--title` for TOML in the manifest (backslash and double quote preceded by a backslash, each `{{`
  written as `\u007b\u007b`), and for Markdown (each of `` \ ` * _ { } [ ] < > `` preceded by a
  backslash) in the standard; `--owner` SHALL be escaped the same way. It SHALL NOT evaluate any value. Accept: `--title 'A "B" {{decide: x}}'` creates a file whose heading is
  `# A "B" \{\{decide: x\}\}` and which yields no open item; the manifest `heading`, for an
  `always-on` kind, is written `"A \"B\" \u007b\u007bdecide: x}}"` and parses to the title;
  `new-bundle --owner 'Acme {{decide: x}}'` creates no open item with the question `x`.
- **SAU-036** `new-standard` and `new-bundle` SHALL call no program and open no file outside
  the repository root (new-standard) or `<dir>` (new-bundle) and the release checkout. They SHALL
  refuse, with the cause phrase `symlink` and exit 1, a write target that is a symlink or that
  resolves outside the root. Accept: with `standards/languages` as a symlink to a directory
  outside the repository, `new-standard --kind language` exits 1, and the outside directory is
  unchanged; with `standards/README.md` a symlink, exit 1.
- **SAU-037** Running the same `new-standard` command a second time SHALL exit 1 with the cause
  phrase `file exists` and change nothing.

## new-bundle

- **SAU-038** The command line SHALL be `python3 scripts/standards.py new-bundle <dir> --name
  <slug> --owner <text>`. A missing operand or option, a repeated or unknown option, or a second
  operand SHALL be a usage error. The tool SHALL change nothing and exit 1 when: `<dir>` exists and
  is not an empty directory; `<dir>` is a symlink; `<dir>` is the repository root or inside it, or
  contains it; the parent of `<dir>` does not exist; `--name` does not match `[a-z][a-z0-9-]*`;
  `--owner` is empty, has a line end, or has more than 80 characters. Accept: each `[[case]]` with
  command `new-bundle`.
- **SAU-039** On success the tool SHALL create `<dir>` (when absent) with exactly the files of
  `interfaces.toml` `[[bundle_file]]`: `standards/bundle.toml`, `standards/README.md`,
  `standards/standard-design.md`, `standards/specification-chain.md`,
  `standards/git-and-releases.md`, `standards/verification.md`,
  `standards/schemas/bundle-v1.schema.json`, `standards/schemas/repository-settings-v1.schema.json`,
  `standards/schemas/roadmap-v1.schema.json`, `standards.toml`, `scripts/standards.py`, `templates/standards/*.md`, `templates/bundle/*`,
  `LICENSE-CODE`, `ATTRIBUTION.md`, `CHANGELOG.md`, `AGENTS.md`, and the generated
  `.agents/skills/s-*/SKILL.md` and `.claude/skills/s-*` links. It SHALL print `created: <path>`
  for each file (sorted, relative to `<dir>`) and the `next steps:` block of the catalog.
  Accept: the sorted file list equals the catalog list.
- **SAU-040** The manifest of the new bundle SHALL have `schema = 1`; `bundle.name` = `--name`;
  `bundle.title` = `Standards of <owner>`; `bundle.owner` = `--owner`; `bundle.source` =
  `{{decide: repository URL of this bundle}}`; `bundle.marker` = the name in capitals with `-` changed to `_`
  followed by `_STANDARDS`; `bundle.generator` = `<name>/standards`; `anchors.catalog` and the
  limits equal the values of the source manifest; no `[[always_on]]`; skill groups
  `s-specification-chain`, `s-git-and-releases`, `s-verification` for the three skeletons, each with a
  description of at most 40 words with a `Not for` clause naming no missing skill; and the procedure
  `s-standard-design` copied from the source manifest. Accept: a test parses the manifest of
  `new-bundle /x --name acme-co --owner "Acme Ltd"` and compares the keys (marker
  `ACME_CO_STANDARDS`).
- **SAU-041** `standards/README.md` of the new bundle SHALL contain the `# <title>` heading, the
  one-line pointers to `standard-design.md`, the prefix table with the rows of the four standards
  sorted (`git-and-releases.md` `GIT`, `specification-chain.md` `SPC`, `standard-design.md` `STD`,
  `verification.md` `VER`), and a licence section whose text is exactly one placeholder line
  `{{decide: licence for this bundle's text}}`. Accept: the file contains the table and the
  placeholder, and `sync --check` lists the placeholder as an open item.
- **SAU-042** `standards/standard-design.md` of the new bundle SHALL be byte-identical to the source
  file, `scripts/standards.py` byte-identical to the running script, `LICENSE-CODE` byte-identical
  to the source file, and `templates/standards/*.md` byte-identical to the source templates.
  Accept: `cmp` for each pair.
- **SAU-043** `ATTRIBUTION.md` SHALL state: the licence of `standard-design.md` (`CC BY 4.0`), its
  source (the `bundle.source` and `bundle.owner` of the source manifest), the code licence of
  `scripts/standards.py` (`MIT`) with its copyright holder as in the SPDX header, and the licence
  of the new bundle's own text as the line `{{decide: licence for this bundle's text}}`. Accept:
  the file contains the four statements.
- **SAU-044** Outside `ATTRIBUTION.md`, `LICENSE-CODE`, and the leading SPDX and copyright comment
  lines of `scripts/standards.py`, no file of `<dir>` SHALL contain the text `projectious` in any
  letter case. Accept: `grep -ril projectious <dir>` lists only `ATTRIBUTION.md`, `LICENSE-CODE`, and
  `scripts/standards.py`, and the last file only at its leading comment lines.
- **SAU-045** Each skeleton standard SHALL be of the kind `interfaces.toml` `[[skeleton]]` names
  (`specification-chain.md` `layout`, `git-and-releases.md` `process`, `verification.md`
  `practice`), contain its kind's sections in order, define the rule IDs listed there, state each
  decision as a placeholder, and contain no company rule text: no text of any company standard,
  no company rule ID outside the three prefixes `SPC`, `GIT`, `VER`, `STD`. Accept: a test checks
  sections and IDs; a similarity check of every skeleton sentence of 8 or more words against the
  company standards finds no equal sentence.
- **SAU-046** `specification-chain.md` SHALL contain, as the subsection `### Ideas` of `## Layout`,
  rules `SPC-006` to `SPC-010` stating the intake of ideas, neutrally: `SPC-006` one file per idea in
  the ideas folder `{{decide: ideas folder path}}` (suggested value: `docs/ideas/`) with the file-name
  pattern `{{decide: idea file-name pattern}}` (suggested value: `<YYYY-MM-DD>-<slug>.md`);
  `SPC-007` the front matter fields: `title`, `status`, `recorded`, `source` always, and `roadmap`,
  `rationale`, `supersededBy` as the status requires (`{{decide: front matter fields by status}}`,
  suggested: `roadmap` for `adopted`, `rationale` for `declined`, `supersededBy` for
  `superseded`); `SPC-008` the statuses `open`, `adopted`, `declined`, `superseded` and that a
  status changes only forward from `open`; `SPC-009` an adopted idea becomes a roadmap item
  `{{decide: roadmap file path}}` before any specification exists; `SPC-010` the chain idea,
  roadmap item, concept, architecture, feature or fix, each step naming its predecessor. The text
  SHALL NOT name `docs/ideas/` outside the suggested values. `## Validation` SHALL state that
  ideas are checked in review and name no tool check. Accept: the subsection exists with the five
  IDs, each placeholder text above occurs unchanged and outside code spans, and the file passes
  `sync --check`.
- **SAU-047** Each skeleton SHALL contain at least three placeholders; `git-and-releases.md` SHALL
  cite `VER-001`, `verification.md` SHALL cite `SPC-001`, and `specification-chain.md` SHALL cite
  `GIT-001`; every cited ID SHALL be defined in the skeletons. Accept: placeholder counts; with
  `verification.md` and its manifest group removed, `sync --check` exits 1 with a finding whose
  `<file>` is `standards/git-and-releases.md` and that contains `VER-001` (`SAU-064`).
- **SAU-048** In `<dir>`, `python3 scripts/standards.py sync --check` SHALL exit 0 on the files as
  created, print one open item per placeholder, and print no `error:`; this SHALL hold whether or not
  `<dir>` is a git repository, and when `<dir>` is copied elsewhere, with no file of the source
  repository present. A following `sync` SHALL print no `write:` or `link:` line. Accept: both
  modes (`git init` run or not), `sync --check --release` exits 1 with one `error:` per placeholder
  (`SAU-054`), and the count of open items equals the count of placeholders outside code in the
  standards plus those in the manifest (`SAU-055`); `bundle.source` (`SAU-040`) is one of them.
- **SAU-049** In `<dir>`, `new-standard` SHALL work as in `SAU-028` to `SAU-037`; if a skeleton
  standard is removed together with its manifest entry while another standard cites its IDs,
  `sync --check` SHALL exit 1 with the finding of `lint.rule-ids` for the citing file (`SAU-064`).
  Accept: `new-standard --file release-notes.md --prefix RLN --kind process --title "Release
  notes" --skill s-git-and-releases` in a fresh bundle exits 0 and the following `sync --check`
  exits 0.
- **SAU-050** When it creates `<dir>` content the tool SHALL write only below `<dir>`, SHALL resolve
  `<dir>` before the first write, and SHALL compute every file text before it creates the first
  file. Accept: with `<dir>` = `../outside-link` (a symlink to an empty directory) exit 1, nothing
  written; with a failing validation of `--owner`, `<dir>` is not created.
- **SAU-051** `templates/bundle/` SHALL contain the skeleton files named in the catalog,
  `README.md`, `standards.toml`, `ATTRIBUTION.md`, `CHANGELOG.md`, with only the variables
  `{{name}}`, `{{title}}`, `{{owner}}`, `{{marker}}`, `{{upstream_source}}`, `{{upstream_owner}}`;
  `CHANGELOG.md` SHALL contain `## [Unreleased]` and no date; `standards.toml` SHALL be valid for the
  schema of the new bundle and contain `profiles = ["cli"]` and `[approval] mode = "owner"`.
  Accept: rendered `standards.toml` passes `check_settings`.

## Placeholders

- **SAU-052** A placeholder SHALL match `\{\{decide: [^{}\n]+\}\}`. In a standard the scan SHALL ignore
  fenced code blocks and code spans; in the manifest it SHALL read the quoted strings only, as
  written in the file (no escape is decoded), and SHALL ignore comments. It SHALL NOT report the words `TODO` or `FIXME` as placeholders. Accept:
  a file with a placeholder in prose, in a fence, and in a code span yields one open item with the
  line number of the prose one; a manifest with a placeholder in a description and one in a comment
  yields one open item with the line number of the description.
- **SAU-053** When `sync --check` or `check` finds a placeholder in a standard or in the
  manifest, it SHALL print
  `warning: open item: <file>:<line>: <question>` on stderr, sorted by file path then line, where
  `<file>` is relative to the bundle root's parent (`standards/<name>` in source mode, `.standards/<name>`
  in consumer mode; `<name>` is `bundle.toml` for the manifest) and `<question>` the text after `decide: `, and SHALL NOT change the exit
  status. Accept: exit 0 with 3 open items in stderr and none in stdout.
- **SAU-054** When `sync --check --release` finds a placeholder, it SHALL print one finding
  `error: <file>:<line>: placeholder remains: <question>; fix: decide and replace it` per
  placeholder on stdout and exit 1; the open item warnings SHALL NOT be printed in that mode.
  `--release` without `--check` SHALL be a usage error, as in consumer mode. Accept: 3
  placeholders give 3 `error:` lines and exit 1; after resolution exit 0.
- **SAU-055** The scan SHALL cover the files of the bundle root that `lint.unlisted-standard`
  treats as standards, `README.md` included, the manifest `bundle.toml`, and no other file; the scan SHALL skip a file over
  1 000 000 bytes without error. Accept: a placeholder in `standards/sources/x.md` or
  in `docs/x.md` yields no open item; a placeholder in `bundle.source` yields one, for
  `standards/bundle.toml`; a placeholder in a skipped
  large file yields none and exit 0.

## Checks

- **SAU-056** Check `lint.unlisted-standard` SHALL fail when a Markdown file of the bundle root,
  other than `README.md` and files below `sources/` and `schemas/`, is in no `[[always_on]]`,
  skill `files`, procedure `file`, or on-demand glob result. Accept: copying `standards/refactoring.md`
  to `standards/x.md` gives the finding of the catalog and exit 1.
- **SAU-057** Check `lint.skill-ref` SHALL fail when a description contains `(s-<x>)` and no skill
  or procedure `s-<x>` exists. Accept: the text `(s-nothing)` in a description gives the finding.
- **SAU-058** Check `lint.purpose-section` SHALL fail when a standard other than `README.md` has no
  line `## Purpose and scope`. Accept: renaming the heading gives the finding with the file name.
- **SAU-059** Check `lint.anchor-line` SHALL fail when a standard other than `README.md` contains an
  italic term outside code (regular expression of the catalog) and no line containing
  `[Semantic Anchors](<anchors.catalog>)` with the manifest's `anchors.catalog` value. Accept:
  `*term*` in prose without the line fails; the same in a code span or fence passes; a line
  linking another URL fails.
- **SAU-060** `sync --check` SHALL accept `--base <ref>` and `--base=<ref>` and `--release`, in any
  order, only in source mode. `--base` or `--release` without `--check`, or in consumer mode, SHALL
  be a usage error. Without `--base`, `lint.vanished-id` and `lint.changelog` SHALL be skipped. If
  `<ref>` does not resolve, the tool SHALL exit 1 with the finding `--base <ref>: ref does not
  resolve`. The tool SHALL pass `<ref>` to git after `--end-of-options` and run git with an
  argument list and a 300 s timeout. Accept: `--base no-such-ref` exits 1 naming the ref;
  `--base --upload-pack=x` exits 1 with the same cause and runs no such program; `--base main`
  exits 0 on a clean tree.
- **SAU-061** Check `lint.vanished-id` SHALL fail, with `--base <ref>`, for each rule ID defined in
  the bundle at `<ref>` that is neither defined nor listed under `## Retired rules` now; a file
  of the bundle that did not exist at `<ref>` contributes nothing. Accept: deleting a rule and its
  ID gives the finding; listing it as retired gives exit 0.
- **SAU-062** Check `lint.changelog` SHALL fail, with `--base <ref>`, when any file below `standards/`
  differs from `<ref>` (added, changed, or deleted) while `CHANGELOG.md` does not differ. Accept:
  touching `standards/README.md` only gives the finding; touching both gives exit 0.
- **SAU-063** Check `lint.retired-owner` SHALL fail when a `## Retired rules` entry names an ID
  whose prefix is defined by rules of another file than the one holding the entry. Accept: an entry
  for `SEC-004` in `git-branching-and-releases.md` gives the finding naming
  `application-security.md`.
- **SAU-064** `lint.rule-ids` SHALL work on any bundle: it SHALL derive prefixes, definitions, and
  retirements from the bundle's own files, with no company constant. Accept: the test of
  `SAU-047` and the same lint on a bundle whose standards use only the prefixes `SPC`, `GIT`,
  `VER`, `STD`.
- **SAU-065** In consumer mode, `check` SHALL run `lint.manifest`, `lint.always-on-size`,
  `lint.rule-ids`, `lint.unlisted-standard`, `lint.skill-ref`, `lint.purpose-section`,
  `lint.anchor-line`, `lint.retired-owner`, and the placeholder scan on the vendored bundle, and
  SHALL NOT run `lint.vanished-id` or `lint.changelog`. A finding SHALL make `check` exit 1.
  Accept: in a consumer repository, with a vendored file changed and its hash updated in
  `lock.json`, the matching finding appears and `check` exits 1.

## Install, sync, check

- **SAU-066** `install <repo>` SHALL behave as `STA-041` and `STA-042` state, vendoring
  `standards/bundle.toml` and `standards/schemas/` with the other bundle files; it SHALL copy
  `standards.py`, `git-graph.py`, and `LICENSE-CODE`, and no `templates/`. Accept: in a temporary
  clone at tag `v3.1.0-test` (a tag made by the test), `install` exits 0; untagged HEAD, a dirty
  tree, and a `source` mismatch exit 1 with the repository unchanged.
- **SAU-067** `sync` SHALL write only the generated skills and links and the text between the
  manifest `marker` lines of `AGENTS.md`, SHALL remove generated skills that are no longer in the
  manifest, and SHALL print one `write:`, `link:`, `rmdir:`, or `unlink:` line per action; `sync
  --check` SHALL write nothing and exit 1 with `stale: <path>; fix: run sync` for each stale view.
  Accept: removing a skill from the manifest and running `sync` removes its directory and link.
- **SAU-068** `check` SHALL exit 1 on a modified vendored file, a stale view, a lint finding
  (`SAU-065`), or an invalid or missing `standards.toml`, and print the summary line
  `<bundle.title> <version>: ok (<counts>)` or `<bundle.title> <version>: FAILED (<reasons>;
  <counts>)`, where `<counts>` follows `SAU-078`. Accept: the summary text uses the manifest title.
- **SAU-069** `check-specs` SHALL behave as `SPL-042` defines; this feature SHALL change only its
  last line, as `SAU-078` states. Accept: `check-specs` output on the repository before and after
  the change is identical except for the last line.
- **SAU-078** `sync --check`, `check`, and `check-specs` SHALL state on their last line on stdout,
  whether they pass or fail, how many items they checked (`VER-045`), in the form
  `interfaces.toml` `format.checked-counts` gives. `sync` without `--check` SHALL print no such
  line. A command that exits before it checks, because of a usage error, an unresolved `--base`
  ref, or a missing or invalid manifest, prints no such line, except `check`, which always prints its
  summary line. Accept: the numbers equal the count of standards, rule IDs, and skills of the bundle, and
  of version directories below `docs/specs/`, each counted by the test on its own; a failing run prints
  the same numbers.
- **SAU-079** When `sync --check` or `check` finds no standard or no rule, it SHALL print the finding
  `message.nothing-checked` and exit 1. When `check-specs` finds no version directory, it SHALL
  exit 0 and give the reason on the last line: `no docs/specs/ directory`. When `docs/specs/` exists
  but holds no version, it SHALL print the finding `message.no-versions` and exit 1. Accept:
  one test per case.

## Changes to existing standards

- **SAU-070** The headings `## Purpose` of `host-gated-release-conformance.md`,
  `## Purpose and applicability` of `human-controlled-host-phase-execution.md`, and `## Purpose and
  relationship to branching` of `software-verification-and-release-engineering.md` SHALL become
  `## Purpose and scope`, with no other change of meaning and no change of any rule ID; links to
  the old anchors SHALL be updated. Accept: `lint.purpose-section` passes; `lint.vanished-id`
  against `v3.0.0` passes; the existing link lint finds no broken anchor.
- **SAU-071** `compatibility-and-machine-interfaces.md` SHALL contain a line linking
  `[Semantic Anchors](<anchors.catalog>)`, as the other standards with italic terms do. Accept:
  `lint.anchor-line` passes for every standard of the bundle.
- **SAU-072** The company bundle SHALL pass every lint of `SAU-010` to `SAU-065` with exit 0 and no
  open item; its always-on word count with `s-standard-design` SHALL be at most 1,100, and the
  constant `ALWAYS_ON_WORDS = 900` SHALL NOT remain in the script. Accept: `sync --check
  --release --base v3.0.0` exits 0; the count is printed by a test and is at most 1,100.
- **SAU-073** `standards/README.md` SHALL have the `STD` row in the prefix table (`SAU-015`), and
  its pointers (`SAU-016`).
- **SAU-074** `CHANGELOG.md` SHALL list under `## [Unreleased]`, in `### Added` and `### Changed`:
  the manifest, `standard-design.md` and `s-standard-design`, the templates, `new-standard`,
  `new-bundle`, placeholders and `--release`, the new lints, the cap of 1,100 words, and the fixes of
  `SAU-070` and `SAU-071`. Accept: the entry contains each of these words in the headline of one
  item.
- **SAU-075** Before the release, `python3 scripts/standards.py sync --check --release --base
  v3.0.0`, `python3 scripts/standards.py check-specs --base main`, and `python3 -m unittest
  discover -s scripts/tests` SHALL exit 0 on the release commit. Accept: the three commands.

## Quality

- **SAU-076** The unit tests in `scripts/tests/` SHALL cover every `[[command]]` and `[[check]]` of
  `interfaces.toml` and every `[[case]]` and `[[manifest_case]]`, with a passing and a failing
  case per check, the golden test of `SAU-014`, and the byte-identity of `SAU-004`; they SHALL run
  offline with `python3 -m unittest discover -s scripts/tests` and exit 0. Accept: a meta-test lists
  the ids and finds a test named after each (`test_<id with dots as underscores>`).

## Non-goals

- **SAU-077** The tool SHALL NOT read, create, validate, or list files of the ideas folder in this
  version: `new-bundle` creates no `docs/` directory and no `docs/ideas/README.md`; `new-standard`,
  `sync`, `check`, and `check-specs` have no check or option for ideas; no lint reads the folder.
  Ideas are checked in review (`SAU-046`). Accept: in a repository, a malformed file
  `docs/ideas/2026-01-01-x.md` (no front matter) leaves the exit code and stdout of `sync
  --check` and `check-specs` unchanged; `new-bundle` output has no path starting `docs/`.

## Security and data

- **Surfaces and trust boundaries:** the CLI arguments of `new-standard` and `new-bundle` (`--file`,
  `--prefix`, `--kind`, `--title`, `--skill`, `--on-demand`, `--name`, `--owner`, `<dir>`) and of
  `sync` (`--base`, `--release`); the manifest and the Markdown standards read by the tool; the
  templates of the release checkout; the git executable; the filesystem. No network, no listener,
  no service. Trusted: the release checkout and its `templates/`. Untrusted: arguments, repository
  and bundle content. Boundaries: arguments to the parser, bundle files to the manifest and lint
  readers, the tool to git, the tool to the target filesystem. The threat model is that of
  `standards-architecture@v6` (*STRIDE*); this table adds the threats of the new commands.

| Threat | Scenario | Mitigation | Residual |
|---|---|---|---|
| Tampering | `--file ../x.md`, an absolute path, or a symlinked `standards/languages` makes a write leave the repository | `SAU-029`, `SAU-036`, `SAU-050` | None known |
| Tampering | `--title` or `--owner` injects TOML keys, Markdown, or a placeholder | `SAU-035`, `SAU-038` | None known |
| Tampering | A manifest path with `..` reads or lists files outside the bundle | `SAU-008` | None known |
| Spoofing | A bundle made by `new-bundle` is mistaken for the company bundle | `SAU-040`, `SAU-044`, `SAU-043` (name, marker, source placeholder, attribution) | Accepted: the owner sets `bundle.source` |
| Information disclosure | The placeholder scan or a lint reads a file outside the bundle | `SAU-055` | None |
| Denial of service | A huge file or a hung git stalls `sync --check` | `SAU-055`, `SAU-060` | A large repository is slow, not unsafe |
| Elevation of privilege | `--base --upload-pack=x` becomes a git option; repository text is run | `SAU-060`, `SAU-002` | None known |
| Repudiation | A scaffold changes the manifest without a trace | Git history, `SAU-062` | Owner approval is a git-host control |

- **Data:** the standards text, the manifest, the templates, the generated skills, `AGENTS.md`
  block. Class: public. Ideas files belong to the repository that holds them and keep its class;
  the tool does not read them (`SAU-077`). The tool stores no data besides repository files;
  retention and deletion are git operations.
- **Secrets, authentication, authorization:** none needed or stored. The control is git-host write
  access and the owner's merge approval.
- **Cryptography:** SHA-256 for `lock.json` (`SDC-018`, hashing row); nothing else.
- **Rule IDs that do not apply** (`PRF-036`): `SDC-017` (no network); `SDC-020`, `SDC-021` (no
  confidential data or keys at rest); `SEC-` rules on sessions, CORS, headers (no served surface);
  `OPS-` rules (no deployed instance).
