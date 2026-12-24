# standards-settings: requirements (feature, v1)

Normative, *EARS* style. IDs `STT-NNN` are unique in this slug, never reused. Basis:
`standards-architecture@v7` (`STA-NNN`). Terms of the basis apply. Additional terms: **list** =
`settings.toml` of the bundle; **setting** = one `[[setting]]` entry of the list; **project value** = the
value of its key in the repository's `standards.toml`; **default** = the value without a project value
(`STT-006`); **weaker** = above the default where `stricter` is `lower`, below it where it is `higher`;
**today** = the local date of the machine; **error** = one line `error: <message>` on stdout, exit 1;
**warning** = one line `warning: <message>` on stderr that does not change the exit status.
`interfaces.toml` holds the settings, the output, and the messages; this file cites their `id`s.

## List

- **STT-001** The bundle SHALL hold the list with the format `setting-list` and the settings `setting.*`.
- **STT-002** The bundle lint SHALL report `list.syntax` or `list.schema` for a list that is not TOML or
  breaks its schema, and check nothing more of it.
- **STT-003** The bundle lint SHALL report a setting that is listed twice, has a key the settings schema
  does not know, has a default that this schema rejects or that differs from the schema's own default,
  names a rule that its `standard` does not define, names a standard outside every skill and the
  always-on block, names an unknown profile, has `stricter` without whole numbers, or has no `stricter`
  although its policy is `stricter-only` or the defaults of its profiles differ (`list.setting`).
- **STT-004** A bundle without the list SHALL get no finding about settings.

## Value in force

- **STT-005** The value in force SHALL be the project value, if there is one and `STT-007` does not reject
  it; else the default.
- **STT-006** The default SHALL be that of a declared profile or overlay, if the setting has one; else the
  company default. Of several, the strictest SHALL apply, whatever the order in `standards.toml`.
- **STT-007** If the policy is `stricter-only`, the project value is weaker than the default, and
  `repository.exceptions` has no entry for the rule of the setting whose `expires` is today or later,
  then the project value SHALL NOT apply, and `check` and `sync --check` SHALL report `value.weaker`.
- **STT-008** A project value SHALL also fit the settings schema; its violations SHALL be reported as
  before. While there are any, the tool SHALL NOT report `value.weaker`.

## Command

- **STT-009** `config` SHALL print all settings in the order of the list; `config <key>` SHALL print one.
  Both SHALL work in both modes and write no file.
- **STT-010** Without an option, `config` SHALL print `output.all`, and `config <key>` SHALL print
  `output.one`, the bare value.
- **STT-011** With `--explain` the output SHALL be `output.explain`; with `--json`, `output.json`, also when
  both are given.
- **STT-012** If a value does not apply (`STT-007`), `config` SHALL print the default, warn with
  `value.weaker`, and exit 0.
- **STT-013** If `standards.toml` does not exist, `config` SHALL use the defaults and warn with
  `settings.missing`. If it is not TOML or breaks the schema, `config` SHALL print the errors and no value.
- **STT-014** If the key is not in the list, `config` SHALL report `key.unknown`; if the bundle has no list,
  `list.none`; if the list is broken, the message of `STT-002`.
- **STT-015** Two keys, an unknown option, or a repeated option SHALL be a usage error (exit 2).
- **STT-016** A text value SHALL be printed on one line with control characters escaped.

## Generated views

- **STT-017** Where a setting with a whole number has a value in force that differs from the company
  default, the text `output.note` SHALL follow the briefing of its standard in each generated skill and in
  the `AGENTS.md` block. `install`, `sync`, and the checks SHALL agree on it.
- **STT-018** For this text, an exception SHALL count whatever its expiry, so that the text does not
  depend on the clock. A value that applies by an exception SHALL be followed by the last expiry date of
  the exceptions to its rule and the default that applies after it.
- **STT-019** Text values SHALL NOT appear in this text. While `standards.toml` breaks its schema, the
  text SHALL be absent.

## Rules in the standards

- **STT-020** `application-profiles.md` SHALL define the layers, the policy, the use of the command by
  agents, and when a value becomes a setting (`PRF-039` to `PRF-042`). Each rule with a number that is a
  setting SHALL name its key.

## Compatibility

- **STT-021** A repository whose `standards.toml` sets none of the nine numbers SHALL get the same result
  from `check` and the same views as without this feature, apart from changed standards text.
  `agents.review_rounds = 1` SHALL stay valid.

## Security and data

- **Surfaces and trust boundaries:** no new input. `standards.toml` of the repository under check is
  untrusted; it is parsed as TOML and validated before any value is used. New output: the command, and
  numbers in `AGENTS.md` and the skills.
- **STRIDE:** spoofing: no identity is involved; `approved_by` is text that a review confirms. Tampering:
  `standards.toml` is a reviewed file in git, and the list is covered by `lock.json`. Repudiation: git
  history shows who changed a value. Information disclosure: only values of `standards.toml` are printed,
  on the user's terminal. Denial of service: the work grows with the number of settings. Elevation of
  privilege: a repository could try to weaken a limit or to place instructions for agents in `AGENTS.md`;
  `STT-007` and `STT-019` prevent both.
- **Data:** settings; the class of the repository. Nothing is stored or sent.
- **Secrets, authentication, authorization, cryptography:** none.
