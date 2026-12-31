# Security

> How to report a vulnerability, and what the tool protects.


Report a vulnerability with the
[private form on GitHub](https://github.com/projectious-work/standards/security/advisories/new), never in a public
issue. The [security policy](https://github.com/projectious-work/standards/blob/main/SECURITY.md) says what to include
and which versions get fixes.

## What the tool does

- It opens no network connection and starts no program but Git. It runs no content of the repository.
- It treats the content of a repository as untrusted: `install`, `sync`, and the pages it makes are tested with hostile
  names, links, and texts.
- `lock.json` finds changed files. It is no signature; releases are not signed.

Before each release, the [security test plan](https://github.com/projectious-work/standards/blob/main/docs/guides/security-test-plan.md)
is run. The results are in the
[development notes](https://github.com/projectious-work/standards/blob/main/docs/dev-notes/RM-31-penetration-test.md).

## What it cannot do

The rules are text that an agent reads. They do not limit what the agent can do: use the permissions and the sandbox of
your agent for that. The rules are in [Application security](../rules/application-security.md) and
[Agent execution budget](../rules/agent-execution-budget.md).


---
Source: https://projectious-work.github.io/standards/docs/security/index.md
