---
title: Standards for people and coding agents
eyebrow: "projectious.work standards"
tagline: "Engineering rules that AI coding agents load when they need them, and that your repository can check."
cta:
  - label: Get started
    href: /docs/getting-started/
  - label: Read the standards
    href: /rules/
    variant: secondary
  - label: View on GitHub
    href: https://github.com/projectious-work/standards
    variant: secondary
---

They are for teams that build software with agents such as Claude Code or Codex. One command installs them into a Git
repository; from then on, agents get the rules that fit their task, and a check reports what differs. The current
release is **{{< param version >}}** and needs Python 3.11 or newer and Git.

```sh
git clone --branch {{< param version >}} https://github.com/projectious-work/standards /tmp/standards
python3 /tmp/standards/scripts/standards.py install /path/to/repo
```

## What you get

{{< cards >}}
{{< card title="Rules with stable IDs" subtitle="Architecture, security, tests, releases, documentation, interfaces, and work with agents. Each rule can be cited, such as SEC-004." link="/rules/" icon="book" >}}
{{< card title="Small context for agents" subtitle="Three short briefings are always on. Everything else is a skill that an agent loads for the matching task." link="/docs/how-it-works/" icon="folder" >}}
{{< card title="Checks on your computer" subtitle="One Python file without dependencies finds edited rules, invalid settings, and missing proofs. It opens no network connection." link="/docs/reference/commands/" icon="circle-check" >}}
{{< card title="Settings per repository" subtitle="Profiles, languages, approval of merges, and limits are in one file. A deviation needs a reason and an end date." link="/docs/guides/configure/" icon="pencil" >}}
{{< card title="Projects to start from" subtitle="Working templates for Python, TypeScript, Go, Rust, Zig, C, C++, and web pages, with tools and tests." link="/docs/guides/new-project/" icon="player-play" >}}
{{< card title="Your own standards" subtitle="The same tool delivers a bundle of rules that your company writes itself." link="/docs/guides/own-standards/" icon="copy" >}}
{{< /cards >}}

## What it is not

- It does not force an agent. It gives the rules and checks a part of them; a person still approves changes.
- It is not a linter for your code. The language guides say which one to use.
- The rules are the choices of projectious.work. You can take them as they are, set exceptions, or write your own.
- There is no MCP server; agents read files.

The [releases](changelog/_index.md) show what changed, and the [roadmap](docs/roadmap.md) shows what is open. To take
part, read [Contributing](docs/contributing.md).
