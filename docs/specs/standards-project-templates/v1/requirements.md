# standards-project-templates: requirements (feature, v1)

Normative, *EARS* style. IDs `SPT-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v15`
(`STA-NNN`). Terms of the basis apply. Additional terms: **template** = one folder `templates/projects/<language>/` of
the standards repository; **manifest** = its file `template.toml` (format `template`); **project** = the folder that
`new-project` creates; **name** = the value of `--name`; **identifier** = the name with `_` for each `-`; **gate** = the
command `gate` of the manifest; **topic** = an entry of `topics`. `interfaces.toml` holds the languages, topics,
formats, output, and messages; this file cites their `id`s.

## Command

- **SPT-001** `new-project <dir> --language <key> [--name <name>] [--module <path>]` SHALL create a project from the
  template of the language. It SHALL exist in source mode only. A missing `<dir>` or `--language`, a second operand, a
  repeated or unknown option, or `--module` with another language than `go` SHALL be a usage error (exit 2).
- **SPT-002** The name SHALL match `[a-z][a-z0-9]*(-[a-z0-9]+)*` with 2 to 30 characters, and its identifier SHALL be
  none of the `reserved` words of the manifest. Without `--name`, the last part of `<dir>` SHALL be the name. The path
  of `--module` SHALL match `[a-z0-9.-]+(/[A-Za-z0-9._~-]+)*` with at most 200 characters; without it, it SHALL be
  `example.com/<name>`.
- **SPT-003** `<dir>` SHALL be a new folder in an existing one, or an existing folder that holds nothing but `.git` and
  `LICENSE`. It SHALL NOT be a symlink, and SHALL NOT be inside the standards repository or contain it.
- **SPT-004** The project SHALL hold every file of the template except the manifest, at the same path. In paths and
  contents, `starter-app` SHALL become the name, `starter_app` the identifier, `STARTER_APP` the identifier in capital
  letters, and `example.com/starter-app` the path of `--module`. Nothing else SHALL change, with the exception of
  `SPT-005`.
- **SPT-005** For `zig`, the `fingerprint` in `build.zig.zon` SHALL be computed: the upper 32 bits are the CRC-32 of
  the identifier, the lower 32 bits the first four bytes of the SHA-256 of `<identifier>\n`, or 1 if they are 0 or
  0xffffffff. The compiler refuses the value of another name.
- **SPT-006** After the files, the command SHALL install the standards as `install` does, with its conditions and
  its option `--allow-unreleased`. All conditions of `SPT-002`, `SPT-003`, and `install` SHALL be checked before the
  first write, and all findings SHALL be reported in one run (`project.*`, exit 1). If a write fails, everything that
  the command created SHALL be removed, and nothing else.
- **SPT-007** The command SHALL start no program except the git calls of `install`, open no connection, and run no
  content of a template. The same arguments and commit SHALL give the same files.
- **SPT-008** On success the command SHALL print `output.created`, with the `setup` and `gate` of the manifest among
  the next steps, and exit 0.

## Templates

- **SPT-009** There SHALL be one template for each entry of `languages`, and a guide for each. The manifest SHALL have
  the form of `template`. Templates SHALL NOT be vendored, and `new-bundle` SHALL NOT copy them.
- **SPT-010** Each template SHALL be a working example. For `web` it SHALL be a static page that lists tasks with their
  due time. For the others it SHALL be a command line program with the behavior `example`, split into rules without
  file access, an adapter that reads and validates the file, and the command line that connects them (`ARC-006` to
  `ARC-009`).
- **SPT-011** Each template SHALL hold tests of the rules and of the program from outside, with valid and invalid
  input; for `web`, a browser test for the widths 320 and 1280 CSS pixels in light and dark, which finds no WCAG 2.2 AA
  violation with axe and no sideways scrolling.
- **SPT-012** Each template SHALL hold: `README.md` that says what to replace, `AGENTS.md`, `CLAUDE.md` with only
  `@AGENTS.md`, `standards.toml` with the language and a profile, `.gitignore`, and `.env.example` if the example reads
  the environment. `.env` SHALL be ignored by git. No file SHALL hold a secret or a licence text for the project.
- **SPT-013** The tools, their settings, and the verification commands SHALL be those of the guide of the language.
  Versions SHALL be pinned: in a lockfile or by content hash where the ecosystem has one, and the toolchain in the
  file that the guide names. Where the package manager supports a waiting time for new versions, it SHALL be set to 7
  days (`SSC-031`).
- **SPT-014** `sh scripts/check.sh` SHALL be the gate of every template. It SHALL run all verification commands of the
  guide, stop at the first failure, and work from any current folder. It SHALL pass in a new project after `setup`,
  also with `.standards/` and the generated skills in place.
- **SPT-020** The files of the templates SHALL be under the licence 0BSD, stated in `templates/projects/LICENSE`, so
  that a project may use them without a notice.

## Trial of the templates

- **SPT-015** `python3 scripts/check-templates.py [<language>...]` SHALL, for each named template or for all, create a
  project named `billing-api` in a temporary folder outside the repository, run `git init`, `setup`, the gate, and
  `.standards/standards.py check`, then write the `fault` of the manifest and run the gate again, which SHALL fail. It
  SHALL print `output.trial` and exit 0 only if every selected template passed. A missing program of `needs` SHALL be
  reported as not checked, exit 1. An unknown language SHALL be a usage error (exit 2).
- **SPT-016** The unit tests SHALL check offline, for every template: the manifest; that no path and no content of a
  new project contains `starter` in any letter case; that a guide, a key in the settings schema, and a template exist
  for each entry of `languages`; and the behavior of the command.

## Rules in the standards

- **SPT-017** Each guide of a language in `library_languages` SHALL have a table of topics: at most one default and
  any number of allowed libraries for each topic, and the list to avoid. A topic without a sensible recommendation SHALL be left out.
  Which library stands there is text of the guide and no part of this contract. `LNG-004` SHALL describe the table.
- **SPT-018** `standards.toml` MAY hold `[libraries.<language>]` (format `libraries`). The settings schema SHALL refuse
  an unknown language or topic and an empty value. A rule SHALL say: whoever writes code uses the library that this
  table names for a topic, else the default of the guide; the entry needs neither a reason nor an approval; for a topic
  that the guide leaves out, it is the recommendation of the project.
- **SPT-019** The rule SHALL also say what the choice does not lift: name and publisher (`SSC-032`), waiting time
  (`SSC-031`), licence (`SSC-007`), the rules for cryptography and secrets, and the list to avoid, which needs an
  exception (`PRF-005`).
- **SPT-021** The guides `cpp` (`LNG-CPP`) and `web` (`LNG-WEB`) SHALL exist with the sections of their kind, and their keys
  in `repository.languages`. The guides for C and C++ SHALL have a section on assembly. `LNG-014` SHALL also allow a guide
  that the owner asks for before a repository uses the language.
- **SPT-022** `LNG-009` SHALL recommend `new-project` for a new repository, and a rule SHALL require the trial of
  `SPT-015` before a release of the standards and after a change of a template. The changelog SHALL name each change of
  a template that existing projects should copy.
- **SPT-023** The TypeScript guide SHALL name how TypeScript 7 and typescript-eslint are used together, and a linter
  plugin for `LNG-TS-018` that declares support for the current ESLint. The C guide SHALL switch off the check
  `clang-analyzer-security.insecureAPI.DeprecatedOrUnsafeBufferHandling`, which reports every `fprintf` and `memcpy`.

## Quality

- **SPT-024** Performance efficiency: creating a project SHALL take at most 10 seconds on a computer that is at most five
  years old.
- Usability: each finding names the option or the folder, and the fix (`STA-046`).
- Compatibility: a `standards.toml` without `[libraries]` gives the same result as before.

## Security and data

- **Surfaces and trust boundaries:** four arguments, which are untrusted: they are checked against fixed patterns
  before use and never run (`SPT-002`). The templates are part of the release checkout and as trusted as the tool.
  `[libraries]` is untrusted text of the repository under check: its values are checked for their form, and they SHALL NOT
  appear in `AGENTS.md` or in skills.
- **STRIDE:** spoofing: a library name in a guide could be taken over by someone else; name and publisher are checked
  before it enters a guide (`SSC-032`). Tampering: lockfiles and hashes pin what a new project downloads. Repudiation:
  `lock.json` names the commit that the project came from. Information disclosure: templates hold invented data only.
  Denial of service: the command writes a fixed set of files. Elevation of privilege: writing outside `<dir>` is refused
  (`SPT-003`, `STA-050`); no content is run by the command. `check-templates.py` runs the gates and thereby downloaded
  packages, with the rights of the person who starts it.
- **Data:** none stored or sent.
- **Secrets, authentication, authorization, cryptography:** none.
