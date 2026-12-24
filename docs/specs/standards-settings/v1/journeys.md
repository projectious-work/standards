# standards-settings: acceptance journeys (feature, v1)

Each journey is observable and cites requirement IDs; messages are in `interfaces.toml`. `check` means
`check` in a consumer repository and `sync --check` in a source repository. Today is 2026-12-24.

## T1 Read values

1. A `standards.toml` without tuned numbers: `config` prints each setting with its default, exit 0
   (`STT-009`, `STT-010`).
2. `config agents.review_rounds` prints `2`; `config approval.mode` prints `owner` (`STT-010`).
3. `--explain` and `--json` print origin, rule, and policy (`STT-011`).
4. `config agents.rounds`: exit 1 `key.unknown` (`STT-014`). Two keys, `--all`, or `--json` twice: exit 2
   (`STT-015`).
5. No `standards.toml`: the default and `settings.missing`, exit 0. A broken one: exit 1, no value
   (`STT-013`).

## T2 Tune values

1. `agents.parallel_agents = 1`: `config` prints 1 with origin `standards.toml`; `check` reports a stale
   view, and exits 0 after `sync` (`STT-005`, `STT-017`).
2. `agents.parallel_agents = 5`: `check` exits 1 `value.weaker`; `config` prints 3 and warns
   (`STT-007`, `STT-012`).
3. Step 2 with an exception to `BUD-005` that expires today: `check` accepts the value, `config` prints 5
   (`STT-007`). With one that expired yesterday, or one to `BUD-008`: as step 2 (`STT-007`).
4. `security.fix_days = { critical = 3 }`: 3 for critical, 30 for high (`STT-005`).
5. `design.touch_target = 24`: accepted without an exception; `23`: a schema error (`STT-008`).

## T3 Profiles

1. A list with the defaults `cli = 1` and `service = 2` for `agents.parallel_agents`, and a repository with
   both profiles in any order: 1, origin `profile cli` (`STT-006`).
2. A project value of 3 in the same repository: `value.weaker` against the profile's default (`STT-007`).

## T4 Views

1. No tuned number, or only a text value: the views are unchanged (`STT-019`, `STT-021`).
2. `agents.review_rounds = 1`: the `AGENTS.md` block names it after the execution budget (`STT-017`).
3. The same weaker value with an exception: the views name it with the expiry date and the default that
   follows, and stay the same when the date passes (`STT-018`).

## T5 List

1. Each fault of `STT-002` and `STT-003` in the list: one error with the key (`STT-002`, `STT-003`).
2. A bundle made by `new-bundle`: its checks pass; `config` exits 1 `list.none` (`STT-004`, `STT-014`).
3. A reader finds the layers, the policy, and the command in the profiles standard (`STT-020`).
