# standards-change-review: requirements (feature, v2)

Normative, *EARS* style. IDs `STC-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v19`
(`STA-NNN`). Terms of the basis apply. Additional terms: **head** = the commit `HEAD`; **base** = the common commit of
head and `--base` that `git merge-base` names; **change** = the difference between the files of base and head;
**record** = the file of the format `record` that a reviewer fills in; **safeguard** = a test, or a check such as a
linter, with its settings; **place** = one kind of `STC-016` in one file; **data** = the format `safeguards`.
`interfaces.toml` holds the format, the output, and the messages; this file cites their `id`s.

## Command

- **STC-001** `change-review --base <ref>` SHALL print the empty record of the change; with `--check <record>` it
  SHALL check that record. Both SHALL work in both modes. A missing `--base`, a repeated or unknown option, or an
  operand SHALL be a usage error (exit 2).
- **STC-002** If the directory is not a git repository, a commit cannot be found, the value of `--base` has more than
  one meaning in this clone, with or without a suffix such as `~1`, there is no common commit, or the clone lacks
  objects, the command SHALL report `git.repository`, `git.commit`, `git.ambiguous`, `git.base`, or `git.objects`.
- **STC-003** If the change has no file, the command SHALL report `change.empty`, also with `--check`: a check that
  looked at nothing does not pass.

## List of files

- **STC-004** The empty record SHALL hold base, head, and one entry for each file of the change, sorted by path, with
  its kind of change (`added`, `modified`, `deleted`, or `type changed`) and the state `open`, and after them one
  entry for each place (`STC-016`), sorted by file and then in the order of `STC-016`, in the state `open`. A renamed
  file SHALL be one deleted and one added file. A changed submodule SHALL be one entry. Neither settings of git nor
  local replacements (`git replace`, grafts) SHALL change the list.
- **STC-005** The empty record SHALL say in comments how it is filled in. It SHALL be valid TOML in UTF-8 for every
  path and every name of a test, whatever the settings of the terminal. A path that is not valid UTF-8, or that begins
  with `bytes:`, SHALL stand as `bytes:` and its bytes in percent encoding, so that two paths never look the same; a
  carriage return in a name SHALL be kept.

## Check of the record

- **STC-006** The record SHALL be a TOML file of at most 50,000,000 bytes that has the form of `record`: no unknown
  key, every required key with its type, and no blank text in a required key. Otherwise the command SHALL report
  `record.file`, `record.size`, `record.toml`, or `record.form`.
- **STC-007** If base or head of the record is another commit than base or head of the change, the command SHALL
  report `record.commit`.
- **STC-008** Each file of the change SHALL have exactly one entry, with the kind of change that git names, and in the
  state `reviewed`, or `skipped` with a reason. An entry for another file SHALL be a finding too, and so SHALL a
  record in which every file is skipped (`record.files`).
- **STC-009** Each `finding` SHALL name a file of the change or another file of head, the concrete case, a severity of
  `SEC-022`, and a state; the states `accepted` and `refuted` SHALL need a reason (`record.notes`). It MAY name the
  line. An open finding SHALL NOT fail the check. A doubt without a concrete case SHALL have its own place, a
  `question` with a file and a text; it SHALL NOT fail the check either.
- **STC-010** Each `behavior` SHALL name a file as in `STC-009`, what was before, what is after, and whether the
  change is intended (`record.notes`).
- **STC-011** All problems SHALL be reported in one run, with two exceptions: an entry with a wrong form is not
  compared further, and neither is a record of other commits or without them. If there are none, the command SHALL
  print `output.summary` and exit 0; otherwise it SHALL exit 1. The summary SHALL name the value of `--base`, each
  skipped file, each place with its answer, each open or accepted finding, each question, and each behavior.
- **STC-012** The command SHALL write no file and contact no server, also not in a clone that lacks objects. The same
  commits, record, and arguments SHALL give the same output. Without `--check`, every message SHALL go to standard
  error, so that a redirected record holds none.

## Tests and checks that the change touches

- **STC-016** The command SHALL compare each file of the change before and after, and report a place for each of these
  kinds that applies to it:
  1. `test removed`: a named test is gone, or a test file without named tests was deleted;
  2. `test skipped`: a named test, or the part of a test file outside its named tests, has a mark that it did not have
     before and that skips a test, expects its failure, or runs only some tests; a new test with such a mark counts too;
  3. `fewer assertions`: a named test has fewer lines with an assertion than before;
  4. `test changed`: a line of an existing named test, or, in a test file that still exists, a line outside its named
     tests, was removed or changed;
  5. `check settings changed`: the settings of a check, the entry point of `[checks]` in `standards.toml` (before or
     after the change), a file beside it whose name begins with its name, or a hook of the repository was added,
     changed, or deleted;
  6. `finding suppressed`: the file has more marks of the same text than before that silence a linter, a type checker,
     or a scanner; and
  7. `not read`: a file that the data has patterns for is larger than 1,000,000 bytes or is not UTF-8 before or after
     the change, so it was not compared. Then the file has no place of another kind. A new file counts only if it is
     of a language, because only there a pattern could find something.
- **STC-024** Files SHALL be compared line by line. Only the search for patterns SHALL be limited to the first 1,000
  characters of a line; the rest of the line is compared too. A **test file** is one whose path fits the data. A
  **named test** begins at the line that a test pattern of its language finds, together with its attributes, such as
  decorators: the lines directly above it that an attribute pattern finds, each up to its closing bracket if that
  stands on a later line. For a language with patterns for a needed attribute, such as `#[test]` in Rust, only a line
  below such an attribute is a test. A test ends before the first later line that is not blank and not indented deeper
  than its first line; a line at the same indentation that begins with a closing bracket or an opening brace belongs
  to it. Blank lines never count. A second test of the same name in a file SHALL be called `<name> #2`, and so on. If
  a file fits several languages, all of them SHALL apply, and an equal test or mark counts once. A symbolic link SHALL
  be compared by the path that it holds; a submodule has no place.
- **STC-017** These SHALL NOT be a place:
  1. a named test that moved inside the change or got another name, while all its lines, attributes and marks
     included, stayed the same apart from the name. Each test that is gone SHALL be matched with at most one test that
     is new. If it moves from a test file to a file that is none, it is `test removed`, because a test runner may not
     find it there;
  2. a file without named tests that moved unchanged from a test file to another one;
  3. a change of white space, but in Python and YAML the indentation of a line compared with the first line of its
     test or file counts; an entry point whose first line names Python counts as Python;
  4. a new test without a mark;
  5. in a file that also serves other purposes, such as `pyproject.toml`, a change outside the parts for checks; if
     such a file does not parse before or after the change, the whole file is compared; and
  6. in a workflow file, another version of an action that it uses.

  What a file means is not evaluated, and a file that does not parse SHALL still be compared.
- **STC-018** The command SHALL find the kinds of `STC-016` for every language that the settings schema allows in
  `repository.languages`, from the first release on, as the catalog `kinds` assigns them. Test files of any language or
  form SHALL be recognized by their path as well.
- **STC-019** What a test, a mark, an assertion, and a settings file look like in each language SHALL be data of the
  bundle, not of `standards.py`. The bundle lint SHALL report `lint.safeguards` if this data breaks its form, holds a
  pattern that is not valid, or lacks a language that the settings schema allows, or names one that it does not. A
  bundle without the data SHALL get no finding. Its command SHALL say on standard error that places are not looked for
  (`safeguards.none`), a comment in the empty record SHALL say the same, and so SHALL the summary, so that nobody
  takes it for a review without places.
- **STC-020** Each place SHALL name the file, the kind, and a detail with the form that the catalog `detail` gives for
  this kind. Its items SHALL stand in the order of the lines, those of the state before first, and the parts of a
  shared file in the order of the data, separated by a comma and a space. After 10 items it SHALL say `and <n> more`.
  An item with more than 100 characters SHALL be cut to 97 and `...`. Control characters SHALL be escaped.
- **STC-021** The check SHALL find the places again and compare them with the record. Each place SHALL have exactly
  one entry with the same kind and detail, in the state `harmless` with a reason, or `approved` with a reason and the
  name of who approved it (`GIT-076`). A missing entry, one for a place that the change does not have, and one that is
  `open` SHALL be a finding (`record.safeguards`).
- **STC-022** The command SHALL NOT claim that a place weakens anything, and the verification standard SHALL name what
  it cannot see: a test that was weakened without a removed line; code outside the test files that makes a test pass;
  a script that the entry point calls under another name; a rule inside a preset of a linter; a mark that silences a
  finding and takes the place of an equal one in the same file; a style of tests or settings that the data does not
  know; and a change of the data itself.

## Rule in the standards

- **STC-013** `VER-048` SHALL recommend this command, its own git command SHALL give the same list (`--no-renames`),
  and the standard SHALL say that the record goes with the proof of the pull request and is not committed. Its use
  SHALL stay a recommendation. `GIT-076` SHALL name the places as the way to find out whether a change weakens a test
  or a check, and say that `harmless` is the judgment of the reviewer, not of the author.

## Quality

- **STC-015** Performance efficiency: for a change of 2,000 files in a repository of 20,000 files, each call SHALL
  finish within 10 seconds on a computer that is at most five years old.
- Usability: each finding names the file or the entry, and the fix (`STA-046`).
- **STC-023** Reliability: on a fixed set of planted cases, at least one of each kind that applies for each language,
  the command SHALL find every case, and SHALL report no place for new, moved, and only indented tests.

## Security and data

- **Surfaces and trust boundaries:** two arguments, the record, and file names and files that git holds. All of them are
  untrusted: they are parsed and compared, never run. The ref goes to git after `--end-of-options` (`STA-053`).
- **STC-014** The command SHALL print text of the record and paths on one line and without control characters. Of the
  content of changed files it SHALL print only what `STC-020` names. A file SHALL take at most 2 seconds, also one
  with one long line or many lines that nearly fit a pattern; the time of a file never decides what is reported
  (`STC-012`).
- **STRIDE:** spoofing: a reviewer can claim a review that did not take place; the command cannot see it, and the
  summary says so. It cannot see either whether the author of the change answered a place alone. Tampering: an entry
  that is deleted from the record is found, because the check asks git again (`STC-008`, `STC-021`). A change that
  edits the data as well is a change of the standards themselves and visible as a file. Repudiation: the record names
  both commits; who wrote it is shown where it is kept. Information disclosure: the record holds paths, names of
  tests, and findings, so it belongs only where the change itself may be read. Denial of service: limits for the size
  of the record (`STC-006`) and of a file (`STC-016`), time limit for git (`STA-052`), a limit for the length of a
  compared line (`STC-024`), and patterns that are tried with hostile lines (`STC-014`). Elevation of privilege: no
  content is run (`STA-053`).
- **Data:** none stored or sent by the tool. The record has the class of the repository.
- **Secrets, authentication, authorization, cryptography:** none.
