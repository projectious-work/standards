# starter-app

Lists the tasks of a JSON file that are due.

```sh
uv sync --locked
uv run starter-app tasks.json
```

Without a file, the environment variable `STARTER_APP_FILE` names it. A task has a `title` and a time `due` with a
time zone:

```json
[{ "title": "Send the report", "due": "2026-01-05T09:00:00+01:00" }]
```

Checks before a merge: `sh scripts/check.sh`. They need the version of uv in `.tool-versions`.

## Replace the example

This project started from a template. It is a small working program; put your own in its place:

1. Choose a licence and add its text as `LICENSE`.
2. Change `description` in `pyproject.toml`, the text above, and `AGENTS.md`.
3. Replace the rules in `src/starter_app/core.py` first, together with `tests/test_core.py`.
4. Then replace the adapter in `files.py` and the command line in `cli.py`, with `tests/test_cli.py`.
5. Remove dependencies that you no longer need: `uv remove pydantic`, and then delete the line
   `plugins` below `[tool.mypy]` in `pyproject.toml`.
6. Delete this section.
