# Security policy

## Report a vulnerability

Do not open a public issue for a vulnerability or an exposed secret. Use GitHub's private form:

<https://github.com/projectious-work/standards/security/advisories/new>

Include the version (`python3 .standards/standards.py --version`), the operating system, the steps, and what an
attacker gains. Remove real secrets and personal data. The maintainers aim to answer within seven days, then assess the
report and agree with you on when it becomes public. You are named in the release notes if you wish.

## Supported versions

Fixes go into the latest [release](https://github.com/projectious-work/standards/releases/latest). Older versions get
none; upgrade by installing the latest one.

## In scope

- `scripts/standards.py` and `scripts/git-graph.py`: writing or reading outside the repository, starting a program,
  hostile content on a generated page or in the terminal, and a check that passes although it should not.
- The project templates in `templates/projects/` and the packages that they lock.
- A rule that makes software less secure when someone follows it.
- The documentation site.

## Out of scope

- An agent that ignores a rule. The rules are instructions, not a sandbox; open an issue if a rule is misleading.
- Someone who can already change the repository and its `lock.json`. The file finds accidental edits; it is no
  signature.
- Vulnerabilities in Git, Python, or your agent. Report them to their projects.

[How the tool protects a repository](https://projectious-work.github.io/standards/docs/security/) has more.
