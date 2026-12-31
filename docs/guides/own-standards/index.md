# Write your own standards

> Create a bundle with the rules of your company and deliver it with the same tool.


Fork nothing: create a repository of your own that uses the tool with your rules.

```sh
python3 /tmp/standards/scripts/standards.py new-bundle ../acme-standards --name acme --owner "Acme Ltd"
cd ../acme-standards
python3 scripts/standards.py new-standard --file release-notes.md --prefix RLN \
  --kind process --title "Release notes" --skill s-releases
```

The new bundle holds a few skeleton standards with open questions of the form `{{decide: ...}}`. Answer them, write your
rules, and generate the skills:

```sh
python3 scripts/standards.py sync
python3 scripts/standards.py sync --check             # lists what is still open
python3 scripts/standards.py sync --check --release   # fails while something is open
```

Then set a tag, and install the bundle into a repository with your own copy of the tool:
`python3 scripts/standards.py install <repository>`.

How to write a rule that an agent can follow is in [Standard design](../../rules/standard-design.md).


---
Source: https://projectious-work.github.io/standards/docs/guides/own-standards/index.md
