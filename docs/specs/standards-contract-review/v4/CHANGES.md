# Changes from standards-contract-review@v3

Rationale: the review of the code found two ways around the protection that v3 prescribes word for word (roadmap item
RM-55).

- Added: none.
- Changed: `STV-074` and the security section (what stays possible in the engine of Safari), `STV-047` (wording: without a page service the file is handed over). In `interfaces.toml`:
  `prototype.frame.prefix` and its reason, `prototype.frame.content`, and the new `policy.frame_no_address` (`STV-074`), format `choices` (a column without a task holds the word
  `nothing`, `STV-078`), format `values` (what counts as a character, and the limits of a number, `STV-076`). In
  `journeys.md`: V11.1 tries both ways.
- Retired: none.

Files that differ from v3: `SPEC.toml`, `requirements.md`, `interfaces.toml`, `journeys.md`, `overview.md`,
`summary.md`, `CHANGES.md`; new: `design/choices.txt`; removed: `diagrams/flow.toml`, `diagrams/sequence.toml`,
`design/check-specs.txt`, `design/decide-before.png`, `design/decide-after.png`, `design/prototype.png`,
`design/switches.png`, `design/values.png`, `design/order.png`.
