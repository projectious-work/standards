# AGENTS.md

Command line program in Python. `README.md` says how to run it.

- `src/starter_app/core.py` holds the rules and imports no other module of this package.
  `files.py` reads and validates; `cli.py` wires both and prints.
- A new dependency states its purpose in `pyproject.toml`.
- While you work: `sh scripts/check.sh`. Before a merge, commit and run `scripts/check merge > ../proof.txt`; the
  proof goes into the pull request and the squash message (`VER-068`).
