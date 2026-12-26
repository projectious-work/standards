# standards-change-review: requirements (feature, v1)

Normative, *EARS* style. IDs `STC-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v14`
(`STA-NNN`). Terms of the basis apply. Additional terms: **head** = the commit `HEAD`; **base** = the common commit of
head and `--base` that `git merge-base` names; **change** = the difference between the files of base and head;
**record** = the file of the format `record` that a reviewer fills in. `interfaces.toml` holds the format, the output,
and the messages; this file cites their `id`s.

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
  its kind of change (`added`, `modified`, `deleted`, or `type changed`) and the state `open`. A renamed file SHALL be
  one deleted and one added file. A changed submodule SHALL be one entry. Neither settings of git nor local
  replacements (`git replace`, grafts) SHALL change the list.
- **STC-005** The empty record SHALL say in comments how it is filled in. It SHALL be valid TOML in UTF-8 for every
  path, whatever the settings of the terminal. A path that is not valid UTF-8, or that begins with `bytes:`, SHALL
  stand as `bytes:` and its bytes in percent encoding, so that two paths never look the same; a carriage return in a
  name SHALL be kept.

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
  skipped file, each open or accepted finding, each question, and each behavior.
- **STC-012** The command SHALL write no file and contact no server, also not in a clone that lacks objects. The same
  commits, record, and arguments SHALL give the same output. Without `--check`, every message SHALL go to standard
  error, so that a redirected record holds none.

## Rule in the standards

- **STC-013** `VER-048` SHALL recommend this command, its own git command SHALL give the same list (`--no-renames`),
  and the standard SHALL say that the record goes with the proof of the pull request and is not committed. Its use
  SHALL stay a recommendation.

## Quality

- **STC-015** Performance efficiency: for a change of 2,000 files in a repository of 20,000 files, each call SHALL
  finish within 5 seconds on a computer that is at most five years old.
- Usability: each finding names the file or the entry, and the fix (`STA-046`).

## Security and data

- **Surfaces and trust boundaries:** two arguments, the record, and file names that git holds. All of them are
  untrusted: they are parsed and compared, never run. The ref goes to git after `--end-of-options` (`STA-053`).
- **STC-014** The command SHALL print text of the record and paths on one line and without control characters. It
  SHALL read no content of the changed files.
- **STRIDE:** spoofing: a reviewer can claim a review that did not take place; the command cannot see it, and the
  summary says so. Tampering: an entry that is deleted from the record is found, because the check asks git again
  (`STC-008`). Repudiation: the record names both commits; who wrote it is shown where it is kept. Information
  disclosure: the record holds paths and findings, so it belongs only where the change itself may be read. Denial of
  service: limit for the size of the record (`STC-006`), time limit for git (`STA-052`). Elevation of privilege: no
  content is run (`STA-053`).
- **Data:** none stored or sent by the tool. The record has the class of the repository.
- **Secrets, authentication, authorization, cryptography:** none.
