# Changes from standards-architecture@v2

Rationale: placeholders that the authoring commands write into `standards/bundle.toml` were neither open items nor release errors, so a bundle could be released with an undecided source or a draft skill description (roadmap item RM-6).

- Added: none.
- Changed: `STA-029` and `STA-030` (the scan covers the quoted strings of the manifest), `STA-053` (an escaped title or owner creates no placeholder).
- Retired: none.

Files that differ from v2: `SPEC.toml` (version, status, `supersedes`, `roadmap`), `requirements.md` (the three requirements, title), `interfaces.toml` (`format.placeholder`, header), `journeys.md` (A4, title), `overview.md` (title, section "Changes from v2").
