# standards-flags: requirements (feature, v1)

Normative, *EARS* style. IDs `STF-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v5` (`STA-NNN`). Terms of the basis apply. Additional terms: **registry** =
`flags.toml` in the repository root; **flag** = one `[[flag]]` entry of the registry; **today** = the
local date of the machine that runs the tool; **error** = one line `error: <message>` on stdout, exit
1; **warning** = one line `warning: <message>` on stderr that does not change the exit status.
`interfaces.toml` holds the keys and every message; this file cites their `id`s.

## Registry

- **STF-001** `check` and `sync --check` SHALL check the registry. If no file system entry `flags.toml`
  exists, the tool SHALL print nothing about flags.
- **STF-002** If the entry is not a regular file or a symlink to one, the tool SHALL report
  `registry.not-file`; if it resolves outside the repository, `registry.outside`. In both cases it
  SHALL NOT read the content.
- **STF-003** The registry SHALL have the keys of `format.flag-registry`. If it is not UTF-8, not TOML,
  or violates the schema `$defs.flag_registry` of the settings schema, the tool SHALL report each cause
  with its key path (`registry.syntax`, `registry.schema`) and check nothing more of it.
- **STF-004** The tool SHALL ignore unknown keys of a flag, so that a repository can keep fields of its
  own. An unknown top-level key SHALL be reported as `registry.schema`, so that a misspelled table
  does not hide its flags.

## Entries

- **STF-005** If a `name` is listed more than once, the tool SHALL report `flag.twice` once for that
  name.
- **STF-006** If a flag of kind `release` or `experiment` has no `remove-by`, the tool SHALL report
  `flag.no-date`.
- **STF-007** If a flag of kind `release` or `experiment` has `default = "on"`, the tool SHALL report
  `flag.default-on`. Without `default` such a flag counts as off, and the tool SHALL print nothing
  about it.
- **STF-008** If a flag of kind `operational` has no `default`, the tool SHALL warn with
  `flag.no-default`.

## Overdue flags

- **STF-009** If the `remove-by` of a flag of any kind lies before today, the tool SHALL warn with
  `flag.overdue` and the number of days between that date and today. On the date itself the flag is
  not overdue.
- **STF-010** `flag.overdue` SHALL stay a warning in every command, `sync --check --release` included.
- **STF-011** The tool SHALL NOT limit how far `remove-by` lies in the future or how often it changes.
- **STF-012** Errors and warnings SHALL appear in the order of the registry. An error about one flag
  SHALL NOT suppress the messages about another, except as `STF-003` says.

## Rules in the standards

- **STF-013** `software-architecture-and-code-design.md` SHALL state in `ARC-039` the file name, the
  table, and the optional field `default`, and SHALL show the example of `format.flag-registry`.
- **STF-014** The same standard SHALL hold a new rule `ARC-079`: a release or experiment flag is off in
  production until it is switched on deliberately; a flag whose value is missing, unknown, or
  unreadable takes its default, which is off for these two kinds, and the application logs that it did
  so; an operational flag states in the registry which state is the safe one.
- **STF-015** The standard SHALL say that the tool reads only the registry: that code reads no unlisted
  flag, and that the old code path is gone, stays with the repository's own tools and review.

## Compatibility

- **STF-016** A repository without `flags.toml` SHALL get the same result from `check` as from release
  v3.4.0, apart from the version and changed standards text.

## Security and data

- **Surfaces and trust boundaries:** one new untrusted input, the registry of the repository under
  check. It is parsed as TOML and validated; its strings are compared and printed, never run.
- **STRIDE:** spoofing: no identity is involved; `owner` is text, not a login. Tampering: the registry
  is a reviewed file in git. Repudiation: git history shows who moved a date. Information disclosure:
  a symlink that leaves the repository is refused (`STF-002`). Denial of service: the work grows with
  the number of flags. Elevation of privilege: nothing is executed; control characters in `name` and
  `owner` violate the schema, so that they cannot change what a terminal shows.
- **Data:** flag names, owners, and dates; the class of the repository. `owner` SHOULD name a team or
  role, not a private contact detail. Nothing is stored or sent.
- **Secrets, authentication, authorization, cryptography:** none.
