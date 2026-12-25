# standards-rule-impact: requirements (feature, v1)

Normative, *EARS* style. IDs `STI-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v8` (`STA-NNN`). Terms of the basis apply. Additional terms: **rule** = the rule
ID given as argument; **home** = the standard that defines the rule or lists it as retired; **citation** =
a place that holds the rule ID as a whole, or a range such as `ABC-001` to `ABC-009` that includes it.
`interfaces.toml` holds the output and the messages; this file cites their `id`s.

## Command

- **STI-001** `impact <rule ID>` SHALL print `output.text`; with `--json`, `output.json`. Both SHALL hold
  the same facts, work in both modes, and write no file.
- **STI-002** If no standard defines the rule or lists it as retired, `impact` SHALL report `rule.unknown`.
- **STI-003** No ID, two IDs, an unknown option, or a repeated option SHALL be a usage error (exit 2).
- **STI-004** For a known rule the exit status SHALL be 0, with or without citations.

## What is listed

- **STI-005** The output SHALL name the file and line of the rule, whether it is retired, each skill that
  carries the home, and whether the home is part of the `AGENTS.md` block. A skill carries a standard
  that the manifest lists for it, on demand included.
- **STI-006** The group `rules` SHALL hold each other rule of the bundle whose text cites the rule, once,
  with its first citation. The text of a rule ends at the next rule or heading.
- **STI-007** The group `standards` SHALL hold each other citation in the Markdown files, TOML files, and
  schemas of the bundle. The definition of the rule and its entry under `## Retired rules` are no
  citations, and neither is the text of the rule itself.
- **STI-008** The group `specifications` SHALL hold each citation in the newest version of each
  specification in `docs/specs/`. Citations in older versions SHALL only be counted.
- **STI-009** The group `files` SHALL hold each citation in every other text file that git tracks or would
  add. Generated skills, their links, the `AGENTS.md` block, links, and binary files SHALL be left out.
- **STI-010** The output SHALL say how many files were searched.
- **STI-011** Each group SHALL be sorted by file and line, one entry per line of a file. The group `rules`
  SHALL follow the order of the standards. The same files SHALL give the same output.
- **STI-012** A path with a character that cannot be printed SHALL be escaped in `output.text`. If the
  directory is not a git repository, `impact` SHALL report `repo.git`.

## Security and data

- **Surfaces and trust boundaries:** one new argument, the rule ID. It is compared with the IDs of the
  bundle and used in a search only as literal text. The files of the repository are untrusted; the
  command reads them, does not follow links, and prints no content of them, only paths and lines.
- **STRIDE:** spoofing, repudiation: no identity and no state is involved. Tampering: the command writes
  nothing. Information disclosure: paths of the user's own repository on the user's terminal; a link to a
  file outside is not read. Denial of service: the work grows with the size of the repository. Elevation
  of privilege: no content is run; the only program started is git (`STA-051`).
- **Data:** none stored or sent; the output has the class of the repository.
- **Secrets, authentication, authorization, cryptography:** none.
