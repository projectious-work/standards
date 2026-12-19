# Changes from standards-authoring@v2

Rationale: placeholders that the authoring commands write into `standards/bundle.toml` were neither open items nor release errors, so a bundle could be released with an undecided source or a draft skill description (roadmap item RM-6).

- Added: none.
- Changed: `SAU-035` (`{{` of a title or owner is escaped in TOML), `SAU-048` (open items include the manifest), `SAU-052`, `SAU-053`, and `SAU-055` (the scan covers the quoted strings of the manifest).
- Retired: none.

Files that differ from v2: `SPEC.toml` (version, status, `supersedes`, basis, `roadmap`), `requirements.md` (the five requirements, title, basis references), `interfaces.toml` (`format.placeholder`, header), `journeys.md` (U6, title, basis reference), `overview.md` (title, basis references, decision 5, section "Changes from v2").
