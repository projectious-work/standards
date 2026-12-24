# standards-settings: overview (feature, v1)

Non-normative. Basis: `standards-architecture@v7`. Roadmap item RM-7; idea
`docs/ideas/2026-12-19-layered-settings.md`.

## Goal

A repository changes a number of the rules in one line, without an exception where the change is
stricter, and an agent learns the number that applies here instead of the one in the text.

## The settings of this version

Nine numbers become settings: three limits for agents, four deadlines for vulnerabilities, the interval
of restore tests, and the size of touch targets. Five choices that `standards.toml` already had are listed
too, so that one command shows them all. `interfaces.toml` holds the list.

## Decisions

- **Defaults stay as they are.** The numbers are those of the rules before this version.
- **Stricter is free, weaker needs an exception.** This applies to every number except the touch target,
  whose rule is a recommendation (`UID-021`). Its lower limit is 24 pixels, the minimum of WCAG 2.2 AA.
- **A weaker value without an exception does not apply.** The check fails, and `config` prints the default
  with a warning, so that an agent never works with a value nobody approved.
- **No setting for the function length.** The linter configuration holds it already (`ARC-024`), and a
  second place could contradict it. The same holds for the age limit in `models.toml`.
- **No policy `locked`.** The idea proposed it, but a value that nobody may change is a rule, not a setting.
- **No own default for a profile yet.** The list supports it, and the tests cover it. No profile has a
  reason for another number today, and inventing one would add rules nobody asked for.
- **No second layer for an organisation.** A bundle made by `new-bundle` has its own list; bundles are not
  combined (`STS-011`).
- **Views name numbers only.** Free text from `standards.toml` never enters `AGENTS.md`.

## Risks

- One exception covers every setting of its rule: an exception to `SSC-028` allows a weaker deadline for
  all four severities. The reason of the exception names the one that is meant.
- After a number changes, `check` reports stale views until `sync` ran. The message says so.

## Trace: architecture requirements to feature requirements

| STA | STT |
|---|---|
| `STA-062` | `STT-001` to `STT-004` |
| `STA-063` | `STT-005` to `STT-016` |
| `STA-064` | `STT-017` to `STT-019` |
| `STA-040`, `STA-046` | messages in `interfaces.toml` |
| `STS-046`, `STS-047` (concept) | `STT-005` to `STT-021` |
