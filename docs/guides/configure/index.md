# Configure a repository

> Choose profiles, languages, approval, and limits in standards.toml.


All choices of a repository are in `standards.toml` in its root. After a change, run
`python3 .standards/standards.py sync`, because the skills name values that differ from the default, and then `check`.

## Choose profiles

`repository.profiles` lists every kind of software in the repository.

| Profile | For |
|---|---|
| `cli` | A command-line program |
| `service` | A service or worker, also a remote MCP server |
| `ui` | An application with a user interface |
| `mcp-server` | An MCP server |
| `agent` | An AI agent, a skill, or agent instructions |
| `library` | A library or SDK |
| `schema-package` | A schema, protocol, or process package |
| `infrastructure` | Infrastructure or a template product |
| `documentation` | Documentation or a website |

`repository.overlays` adds one of two special conditions: `host-gated-release` when a release needs a person at the
native computer, and `realtime` for a simulation with a time budget.

What each one asks for is in [Application profiles](../../rules/application-profiles.md#profiles).

## Choose who approves merges

| `approval.mode` | Who approves |
|---|---|
| `owner` (default) | The owner, every merge |
| `second-person` | Someone listed in `approval.approvers` who is not the author |
| `pre-approved` | The owner; an agent may merge the classes in `approval.pre_approved` when all checks pass |

```toml
[approval]
mode = "pre-approved"
pre_approved = ["docs-only", "dependency-patch", "small-fix"]
```

Deletions of history or data and releases always need a person.

The rules are in [Approval modes](../../rules/git-branching-and-releases.md#approval-modes).

## Declare agents

Name the models and AI services that may work on the repository, and the highest class of data that each service may
receive:

```toml
[agents]
models = { default = "<model-id>", review = "<model-id>" }
ai_services = ["Anthropic API (Claude Code)"]
service_data_class = { "Anthropic API (Claude Code)" = "public" }
```

## See and change a value

```sh
python3 .standards/standards.py config                            # all values in force
python3 .standards/standards.py config agents.review_rounds --explain   # origin, rule, and policy
```

A stricter value needs no exception. Here critical vulnerabilities have to be fixed in three days instead of seven:

```toml
[security]
fix_days = { critical = 3 }
```

## Record an exception

A rule that applies but is not met needs an entry. After the date, the rule applies again.

```toml
[[repository.exceptions]]
rule = "SSC-013"
reason = "Releases are not signed yet: no signing identity exists."
approved_by = "Dana Example"
expires = "2027-06-30"
```

An agent may propose an exception, and a person approves it (`PRF-006`).

All tables are described in [Repository settings](../../rules/application-profiles.md#repository-settings).


---
Source: https://projectious-work.github.io/standards/docs/guides/configure/index.md
