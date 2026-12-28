# standards-project-templates: requirements (feature, v1)

Normative, *EARS* style. IDs `SPT-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v17`
(`STA-NNN`). Terms of the basis apply. Additional terms: **template** = one folder `templates/projects/<language>/` of
the standards repository; **manifest** = its file `template.toml` (format `template`); **project** = the folder that
`new-project` creates; **name** = the value of `--name`; **identifier** = the name with `_` for each `-`; **gate** = the
command `gate` of the manifest; **topic** = an entry of `topics`. `interfaces.toml` holds the languages, topics,
formats, output, and messages; this file cites their `id`s.

## Command

- **SPT-001** `new-project <dir> --language <key> [--name <name>] [--module <path>] [--allow-unreleased]` SHALL create a
  project from the template of the language. It SHALL exist in source mode only. A missing `<dir>` or `--language`, a
  second operand, a repeated or unknown option, or `--module` with another language than `go` SHALL be a usage error
  (exit 2).
- **SPT-002** The name SHALL match `[a-z][a-z0-9]*(-[a-z0-9]+)*` with 2 to 30 characters, and neither the name nor its
  identifier SHALL be one of the `reserved` words of the manifest. Without `--name`, the last part of the absolute path
  of `<dir>` SHALL be the name. The path of `--module` SHALL have at most 200 characters and match `module_path`;
  without it, it SHALL be `example.com/<name>`.
- **SPT-003** `<dir>` SHALL be a new folder in an existing one, or an existing folder that holds nothing but `.git` and
  `LICENSE`. It SHALL NOT be a symlink, and SHALL NOT be inside the standards repository or contain it.
- **SPT-004** The project SHALL hold every file that git tracks below the template at `HEAD`, except the manifest, at
  the same path and with its executable bit. A tracked symlink SHALL be `project.template`. In paths and contents,
  `example.com/starter-app` SHALL become the path of `--module`, `starter-app` the name, `starter_app` the identifier,
  and `STARTER_APP` the identifier in capital letters: in one pass, the longest text first, without replacing in what
  was inserted. Only `SPT-005` and the installation of the standards SHALL change anything else.
- **SPT-005** For `zig`, the `fingerprint` in `build.zig.zon` SHALL be computed: the upper 32 bits are the CRC-32 of
  the identifier, the lower 32 bits the first four bytes of the SHA-256 of the identifier, read as a big-endian number,
  or 1 if that is 0 or 0xffffffff. The compiler refuses the value of another name.
- **SPT-006** Then the command SHALL install the standards as `install` does. Before the first write it SHALL check, in
  this order, language, template (`project.template`), folder, name, module path, and the conditions of `install` (`project.checkout`), and report all
  findings in one run; with an unknown language, or a manifest that is not valid,
  the reserved words are not checked. Of several causes for `project.checkout`, only the first in the order of its text
  SHALL be reported. If a write fails, also one of the
  installation, everything that the command created SHALL be removed, and nothing else. What cannot be removed SHALL be
  named (`project.write`).
- **SPT-007** The command SHALL start no program except git, open no connection, and run no content of a template. The
  same arguments and commit SHALL give the same files.
- **SPT-008** On success the command SHALL print `output.created`, with the `setup` and `gate` of the manifest among
  the next steps, and exit 0. Folder and commands SHALL be quoted for a POSIX shell where they need it.

## Templates

- **SPT-009** There SHALL be one template for each entry of `languages`, and a guide for each. The manifest SHALL have
  the form of `template`. Templates SHALL NOT be vendored, and `new-bundle` SHALL NOT copy them. The languages that
  `new-project` knows SHALL be the folders below `templates/projects/` with a tracked manifest; if there is none, as in
  such a bundle, it SHALL report `project.none` and nothing else.
- **SPT-010** Each template SHALL be a working example. For `web` it SHALL be a static page that lists tasks with their
  due time. For the others it SHALL be a command line program with the behavior `example`, split into rules without
  file access, an adapter that reads and validates the file, and the command line that connects them (`ARC-006` to
  `ARC-009`).
- **SPT-011** Each template SHALL hold tests of the rules and of the program from outside, with valid and invalid
  input; for `web`, a browser test for the widths 320 and 1280 CSS pixels in light and dark, which finds no WCAG 2.2 AA
  violation with axe and no sideways scrolling.
- **SPT-012** Each template SHALL hold: `README.md` that says what to replace, `AGENTS.md`, `CLAUDE.md` with only
  `@AGENTS.md`, `standards.toml` with the profile and the language of `languages`, `.gitignore`, `.tool-versions` where
  `SPT-013` asks for it, and `.env.example` if the example reads the environment. `.env` SHALL be ignored by git. No file SHALL hold a secret or a licence text for
  the project.
- **SPT-013** The tools, their settings, and the verification commands SHALL be those of the guide of the language.
  Versions SHALL be pinned: libraries in a lockfile or by content hash, the toolchain in the file that the guide names,
  and every formatter, linter, build tool, and package manager that the gate calls and no such file pins in
  `.tool-versions`, one line `<program> <version>` each. Git, the shell, and POSIX utilities SHALL NOT be pinned. Where the
  package manager supports a waiting time for new versions, it SHALL be set to 7 days (`SSC-031`).
- **SPT-014** `sh scripts/check.sh` SHALL be the gate of every template. It SHALL run all verification commands of the
  guide, stop at the first failure, and work from any current folder. It SHALL fail if a program is missing or, up to
  the number of parts that `.tool-versions` gives, has another version. It SHALL check every file of the language that
  git tracks or could track, except those below `.standards/`, `.agents/skills/`, and `.claude/skills/`, and fail if there
  is none.
- **SPT-025** The gate SHALL pass in a new project after `setup`, for every name that `SPT-002` allows, with
  `.standards/` and the generated skills in place. So nothing in the code whose wrapping, alignment, or order a
  formatter sets SHALL depend on the name; C and C++ use the fixed prefix or namespace `app` instead.
- **SPT-020** The files of the templates SHALL be under the licence 0BSD, stated in `templates/projects/LICENSE`, so
  that a project may use them without a notice.

## Trial of the templates

- **SPT-015** `python3 scripts/check-templates.py [<language>...]` SHALL, for each named template or for all, call
  `new-project --allow-unreleased` with each name of `trial_names` in a temporary folder outside the repository, and run
  there `git init`, `setup`, the gate, and `.standards/standards.py check`. In the project `billing-api` it SHALL then
  write the `fault` of the manifest and run the gate again, which SHALL fail and print the text `reports`. It SHALL
  print `output.trial` and exit 0 only if every selected template passed. A missing program of `needs` SHALL be reported
  as not checked, exit 1. If the checkout is not clean, it SHALL report `project.checkout` and try nothing. An unknown
  language SHALL be a usage error (exit 2). The first name that fails SHALL end the trial of this language, and its folder SHALL stay and be named; the others SHALL be
  removed.
- **SPT-016** The unit tests SHALL check offline, for every template: the manifest; that the files that come from the
  template contain `starter` in no letter case, in path or content; that `reserved` holds every package of the
  lockfile except the project itself; that a guide, a key in the settings schema, and a template exist for each entry of `languages`; and the
  behavior of the command.

## Rules in the standards

- **SPT-017** Each guide of a language in `table_languages` SHALL have a table of topics: at most one default and any
  number of allowed libraries for each topic, and the list to avoid. A topic without a sensible recommendation SHALL be
  left out. The guides for C and Zig keep their short list. Which library stands in a guide is text of the guide and no
  part of this contract. `LNG-004` SHALL describe the table.
- **SPT-018** `standards.toml` MAY hold `[libraries.<language>]` (format `libraries`). The settings schema SHALL refuse
  an unknown language or topic and a value that does not fit. A table for a language that
  `repository.languages` lacks SHALL be allowed. A rule SHALL say: whoever writes code uses the library that this
  table names for a topic, else the default of the guide; the entry needs neither a reason nor an approval; for a topic
  that the guide leaves out, it is the recommendation of the project.
- **SPT-019** The rule SHALL also say what the choice does not lift: name and publisher (`SSC-032`), waiting time
  (`SSC-031`), licence (`SSC-007`), the rules for cryptography and secrets, and the list to avoid, which needs an
  exception (`PRF-005`).
- **SPT-021** The guides `cpp` (`LNG-CPP`) and `web` (`LNG-WEB`) SHALL exist with the sections of their kind, and their keys
  in `repository.languages`. The guide `web` SHALL say that it recommends no library. The guides for C and C++ SHALL have
  a section on assembly. `LNG-007` SHALL exempt from the declaration a script that only runs the checks of the
  declared languages and tests their preconditions, and the configuration and tests that the guide of a declared language asks for. `LNG-014` SHALL also allow a guide
  that the owner asks for before a repository uses the language.
- **SPT-022** `LNG-009` SHALL recommend `new-project` for a new repository. A rule SHALL require, before a release of the
  standards, that the versions in every template are updated to the newest ones that `SSC-031` allows, or that the
  development note names each version that is kept back and why, and that the trial of `SPT-015` then passes. After a
  change of a template or its guide, the trial of this language SHALL pass. The changelog SHALL name each change of
  a template that existing projects should copy.
- **SPT-023** The TypeScript guide SHALL name how TypeScript 7 and typescript-eslint are used together, and a linter
  plugin for `LNG-TS-018` that declares support for the current ESLint. The C guide SHALL switch off the check
  `clang-analyzer-security.insecureAPI.DeprecatedOrUnsafeBufferHandling`, which reports every `fprintf` and `memcpy`, and
  its formatter command SHALL also find files that git does not track yet.

## Quality

- **SPT-024** Performance efficiency: creating a project SHALL take at most 10 seconds on the machine that the
  development note names.
- Usability: each finding of `SPT-006` names the option or the folder, and the fix (`STA-046`).
- Compatibility (`SPT-018`): a `standards.toml` without `[libraries]` gives the same result as before.

## Security and data

- **Surfaces and trust boundaries:** four arguments, which are untrusted: they are checked against fixed patterns
  before use and never run (`SPT-002`). The templates are part of the release checkout and as trusted as the tool.
  `[libraries]` is untrusted text of the repository under check: its values are checked for their form, and they SHALL NOT
  appear in `AGENTS.md` or in skills.
- **Data:** none stored or sent.
- **Secrets, authentication, authorization, cryptography:** none.

| Threat | Scenario | Mitigation | State | Evidence | Residual |
|---|---|---|---|---|---|
| Spoofing | Someone takes over the name of a library that a guide recommends | Name and publisher are checked before it enters a guide or a template (`SSC-032`, `SPT-019`) | planned | none yet | A publisher can be taken over later |
| Tampering | A package is replaced between the release and the start of a project | Lockfiles and hashes (`SPT-013`) | planned | none yet | None known |
| Repudiation | Nobody knows which template a project came from | `lock.json` names the commit (`SPT-006`) | planned | none yet | The user can delete it |
| Information disclosure | Files left over in a template folder, such as `.env`, get into projects | Only tracked files are copied (`SPT-004`); templates hold invented data | planned | none yet | None known |
| Denial of service | A call writes without end | A fixed set of files (`SPT-004`) | planned | none yet | None known |
| Elevation of privilege | An argument leads to a write outside the folder, or runs a command | Fixed patterns, checks of the folder, no content is run (`SPT-002`, `SPT-003`, `SPT-007`) | planned | none yet | The trial runs downloaded packages with the rights of its user (accepted) |
