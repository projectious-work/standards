# Upgrade

> Move a repository to a newer release, go back, or remove the standards.


An upgrade is the installation of a newer tag over the old one. Your `standards.toml` and your part of `AGENTS.md` stay.

1. Read the [releases](../../changelog/_index.md) since your version. Steps for you are under "Migration". Your version
   is in the last line of `python3 .standards/standards.py check`.
2. Install on a branch:

   ```sh
   git clone --branch {{< param version >}} https://github.com/projectious-work/standards /tmp/standards-{{< param version >}}
   python3 /tmp/standards-{{< param version >}}/scripts/standards.py install .
   python3 .standards/standards.py check
   ```

3. Repair what `check` reports, commit, and merge the change like any other.

## What a version number promises

Versions follow Semantic Versioning. A major version contains a rule that you must newly act on, or a renamed file. A
minor version adds or changes rules without that. A rule ID never gets another meaning.

## Go back

Revert the commit of the upgrade. If `check` then reports an unknown setting, remove the setting that came with the newer
release.

## Remove the standards

Delete `.standards/`, the folders `.agents/skills/s-*`, the links `.claude/skills/s-*`, `standards.toml`, and the block
between the `COMPANY_STANDARDS` markers in `AGENTS.md`.


---
Source: https://projectious-work.github.io/standards/docs/guides/upgrade/index.md
