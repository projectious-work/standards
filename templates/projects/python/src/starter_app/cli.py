"""The command line: wires the file to the rules and prints the result."""

import argparse
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from starter_app.core import due_tasks
from starter_app.files import JsonTaskFile, TaskFileError

PROGRAM = "starter-app"
FILE_VARIABLE = "STARTER_APP_FILE"


def main(arguments: Sequence[str] | None = None) -> int:
    """Print the tasks that are due; return the exit code."""
    parser = argparse.ArgumentParser(prog=PROGRAM, description="Lists the tasks that are due.")
    parser.add_argument("file", nargs="?", help=f"JSON file; default: ${FILE_VARIABLE}")
    file = parser.parse_args(arguments).file or os.environ.get(FILE_VARIABLE)
    if not file:
        parser.error(f"name a task file or set {FILE_VARIABLE}")
    try:
        tasks = due_tasks(JsonTaskFile(Path(file)), datetime.now(UTC))
    except TaskFileError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for task in tasks:
        due = task.due.astimezone(UTC).replace(tzinfo=None)
        print(f"{due.isoformat()}Z  {task.title}")
    return 0
