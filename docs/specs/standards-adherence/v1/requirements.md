# standards-adherence: requirements (feature, v1)

Normative, *EARS* style. IDs `STH-NNN` are unique in this slug, never reused. Basis: `standards-architecture@v18`
(`STA-NNN`). Terms of the basis apply. Additional terms: **change** = a commit on the first-parent line of `HEAD`, for
example a squash commit; **record** = a line of the format `record` in the message of a change; **recording is on** =
`adherence.record` is `true` in `standards.toml`; **today** = the local date of the machine. `interfaces.toml` holds the
formats, the command, the output, and the messages; this file cites their `id`s.

## Recording

- **STH-001** The settings schema SHALL accept the table `[adherence]` with the key `record` (format `settings`).
  Without it, recording SHALL be off. No exception and no reason SHALL be needed for either value.
- **STH-002** While recording is on, `sync` and `install` SHALL add the text of the file `request` of the bundle to the `AGENTS.md`
  block, as its last paragraph, so that an agent sees it that loads no skill. The skills SHALL NOT change. While recording
  is off, or if the bundle has no such file, every generated file SHALL be byte-identical to that of a repository without
  the setting. The bundle lint SHALL report `lint.adherence` if the file is not TOML or breaks its format.
- **STH-003** The standard `agent-use.md` SHALL define the records (`AUS-043`) and SHALL ask for them only while
  recording is on. Whoever writes the message of the merge commit adds:
  1. one line for each skill that was loaded for the change;
  2. one line for each skill that was missed (`STH-005`); and
  3. one line for each rule and place where a check program or a review found the rule broken, or where the change repairs
     a break that was merged earlier (`later`).

  The lines go into the pull request first, so that a reviewer sees them. Whoever merges copies them into the message of
  the squash commit. Whoever works without pull requests writes them into the message directly. A finding that matches no
  rule of the standards gets no line.
- **STH-004** A record SHALL name a skill and a rule by their ID only, and cause and place from the fixed lists. It SHALL
  NOT name a person, a task, or a text of the conversation. The standard SHALL say that records become as public as the
  history, and that no record is written for:
  1. a skill of the project whose name must not become public; and
  2. a vulnerability that is not disclosed yet.

## Looking back

- **STH-005** The standard SHALL define how an agent looks for skills that were missed (`AUS-044`), before each merge while
  recording is on:
  1. Read the descriptions in `.agents/skills/`, and name the skills that fit the task and the changed files, before looking
     at what was used.
  2. Compare them with the skills that were loaded.
  3. Give each missing one the first cause of `cause` that is true.

  No further agent is started for it. A retrospective (`AUS-017`) or a learning run does the same for work that is merged
  already, but writes no records: its result goes into its own report.
- **STH-006** The learning run (`AUS-034` to `AUS-037`) SHALL also read the report of `adherence`, and, for sessions, SHALL
  count loaded skills, opened skill files, and opened standards, because a standard that is opened directly often
  leaves no record. It SHALL say how many sessions it read. A cause that comes back leads to a proposal only if the gap did harm,
  for example a broken rule; for a description that did not fit, the proposal is a better description.
- **STH-007** The standard SHALL say that no count is a target, a gate, or a measure of a person or an agent
  (`AUS-045`), and that a rule that mostly a review finds, or somebody later, needs a check (`ABL-025`) or a clearer text.

## Command

- **STH-008** `adherence` SHALL read the messages of the changes from `HEAD` back, the newest 5,000 at most; with
  `--since <ref>`, only those that are not reachable from the ref. It SHALL work in both modes and whether recording is
  on or off. It SHALL say when it left out older changes, and when the clone is shallow.
- **STH-009** It SHALL print `report`:
  1. the number of changes, and the number with at least one record;
  2. for each skill that a record names, in how many changes it was used and missed, and the causes with their number;
  3. the skills of the bundle that no record names, and their number, if at least one record names a skill;
  4. for each rule that a record names, in how many changes each place found it broken;
  5. for each check, in how many changes a line of the format `skipped` names it; and
  6. each entry of `repository.exceptions` in `standards.toml` of the work tree, with its rule, its last day, and the days
     left or `expired`.

  A part without an entry SHALL be left out. The last line SHALL say how many changes have no records, and that what is
  not listed may still have been used or broken.
- **STH-010** In one change, the same skill, rule and place, or check SHALL count once:
  1. A skill that is both used and missed counts as used, without its cause.
  2. A skill that is missed with several causes counts once, with the first of them in the order of `cause`.

  A skill, rule, or check that the bundle does not know SHALL be listed like the others. The order SHALL be:
  1. skills: by the sum of used and missed, descending, then by name;
  2. causes: by number, descending, then in the order of `cause`;
  3. rules: by the sum of `review` and `later`, then by `check`, both descending, then by ID;
  4. checks, and skills that no change names: by name; and
  5. exceptions: by rule, then by last day.
- **STH-011** Only a line feed SHALL end a line; a carriage return before it is ignored. A line that begins with `Skill: `
  or `Finding: ` and breaks the format SHALL NOT count as a record. If there are such lines, the report SHALL give their
  number, and commit and line number of the first three, newest change first, but not their text. A line of the format
  `skipped` SHALL count whatever the rest of the proof says; other lines of a proof SHALL be ignored, because `check-plan`
  judges them.
- **STH-012** The command SHALL give counts and no verdict: exit 0 whenever the report was printed. An unknown or repeated
  option, or a missing value, SHALL be a usage error (exit 2). A ref that names no commit, a folder without git or without
  a commit (`adherence.commit`), and a `standards.toml` that cannot be read or breaks its schema (its errors) SHALL exit 1
  without a report.
- **STH-013** The command SHALL write no file and contact no server. The same history, settings, bundle, and day SHALL give
  the same output (`STA-004`).

## Quality

- **STH-014** Performance efficiency: a call SHALL finish within 3 seconds for 5,000 changes, on a computer that is at
  most five years old.
- Usability: each message names the cause and the fix (`STA-046`).

## Security and data

- **Surfaces and trust boundaries:** arguments, `standards.toml`, and commit messages. All are untrusted: they are
  parsed and counted, never run. The ref goes to git after `--end-of-options` (`STA-053`).
- **STH-015** Of a message, the command SHALL print only skills, causes, rule IDs, places, and checks that match their formats.
  It SHALL NOT print the name or the reason of a skipped check, nor the text of a line that is not readable. Arguments
  SHALL be printed on one line, with control characters escaped.
- **STRIDE:** spoofing: whoever writes a message can claim any record; the numbers are a trend, not a proof, and the
  report says what is missing. Tampering: the history is protected by the git host, not by the tool. Repudiation: each
  record stands in a commit. Information disclosure: records show how a project works and which rules it broke; so
  recording is off until the project switches it on, and `STH-004` limits what they hold and excludes vulnerabilities that
  are not disclosed. Denial of service: at most
  5,000 changes, and the time limit for git (`STA-052`). Elevation of privilege: nothing from a message is run.
- **Data:** names of skills and rules in commit messages. Class: that of the repository. They are kept as long as the
  history. No personal data beyond what git records for each commit.
- **Secrets, authentication, authorization, cryptography:** none.
