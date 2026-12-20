# standards-flags: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. `check` means
`check` in a consumer repository and `sync --check` in a source repository. "The example" is the
example of `format.flag-registry`; today is 2026-12-20 unless a step says otherwise.

## F1 Registry

1. No `flags.toml`: exit 0, no line about flags (`STF-001`, `STF-016`).
2. The example: exit 0, no line about flags (`STF-003`, `STF-007`).
3. An empty file, or only `schema = 1`: exit 0, no line about flags (`STF-003`).
4. A directory or a dangling symlink inside the repository named `flags.toml`: exit 1
   `registry.not-file`; a symlink to a file outside the repository: exit 1 `registry.outside`
   (`STF-002`).
5. A syntax error: exit 1 `registry.syntax` (`STF-003`).
6. `[[flags]]` in place of `[[flag]]`, or `schema = 2`: exit 1 `registry.schema` (`STF-003`,
   `STF-004`).
7. The example with `ticket = "#12"` in a flag: exit 0, no line about flags (`STF-004`).

## F2 Incomplete and contradictory entries

Each change of the example gives exit 1 and the named message:

1. No `owner`, `kind = "beta"`, `created = 2026-11-02` without quotes, or a control character in
   `owner`: `registry.schema` with the key path (`STF-003`).
2. Two, then three entries `new-checkout`: `flag.twice`, once (`STF-005`).
3. `new-checkout` without `remove-by`: `flag.no-date` (`STF-006`).
4. `default = "on"` for `new-checkout`: `flag.default-on` (`STF-007`).

## F3 Warnings

1. `remove-by = "2026-12-19"` for `new-checkout`: exit 0 and `flag.overdue` with `1 day(s)`, the date,
   and `payments team` on stderr (`STF-009`).
2. `remove-by = "2026-12-20"`: no warning (`STF-009`).
3. Step 1 with `sync --check --release`: the same warning, exit 0 (`STF-010`).
4. `fraud-check` with `remove-by = "2026-12-01"`: `flag.overdue` with `19 day(s)` (`STF-009`).
5. `remove-by = "2099-01-01"`: no line about the date (`STF-011`).
6. `fraud-check` without `default`: exit 0 and `flag.no-default` (`STF-008`).
7. `new-checkout` without `remove-by`, and `fraud-check` overdue: exit 1 with both messages
   (`STF-012`).

## F4 Text

1. A reader finds the file format with the example, the safe state, and the limits of the check in the
   section on feature flags of the architecture standard (`STF-013`, `STF-014`, `STF-015`).
