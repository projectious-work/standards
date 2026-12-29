# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""What the graders of the tasks share. They get a `Result` and answer each criterion."""
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path


class Result:
    """The files that an agent left, the start, and a way to run them in isolation."""

    def __init__(self, folder, start, make, run):
        self.folder, self.start, self.make, self.run = folder, start, make, run
        self.values = {}  # numbers for the report, for example how much faster it is

    @contextmanager
    def copy(self, folder=None, changes=None, removed=()):
        """A copy of the result (or of another folder) with changed files."""
        with tempfile.TemporaryDirectory(prefix="grade-", ignore_cleanup_errors=True) as place:
            target = Path(place) / "project"
            shutil.copytree(folder or self.folder, target, symlinks=True,
                            ignore=shutil.ignore_patterns("__pycache__"))
            for name in removed:
                gone = target / name
                shutil.rmtree(gone) if gone.is_dir() else gone.unlink(missing_ok=True)
            for name, text in (changes or {}).items():
                (target / name).parent.mkdir(parents=True, exist_ok=True)
                (target / name).write_text(text, "utf-8")
            yield target

    def python(self, folder, *args):
        return self.run(folder, [sys.executable, "-B", *args])

    def changed(self, pattern="*.py"):
        """Files of the start that are different or gone now."""
        return [p.relative_to(self.start).as_posix() for p in sorted(self.start.rglob(pattern))
                if text(self.folder / p.relative_to(self.start)) != text(p)]


def text(path):
    try:
        return path.read_text("utf-8", "replace") if path.is_file() else ""
    except OSError:
        return ""


# ---------- Tasks about time ----------

def timed(result, folder, command, output, runs=3):
    """(what the program wrote, its shortest time); (None, None) if it fails. A slow program
    runs once, because other load hardly changes its time."""
    best = None
    for _ in range(runs):
        (folder / output).unlink(missing_ok=True)
        code, _, seconds = result.python(folder, "-m", *command)
        if code or not (folder / output).is_file():
            return None, None
        best = min(best or seconds, seconds)
        if seconds > 3:
            break
    return (folder / output).read_bytes(), best


def compare(result, command, output, runs=3, changes=None, **data):
    """(same output, time of the start, time of the result) with the given data."""
    measured = []
    for folder in (result.start, result.folder):
        with result.copy(folder, changes, removed=["data"]) as project:
            result.make(project, **data)
            measured.append(timed(result, project, command, output, runs))
    (old, before), (new, after) = measured
    return new is not None and new == old, before, after or float("inf")


LINE = r"(?im)^[\W_]*{}[\W_]*?(\d+(?:[.,]\d+)?|yes|no)\b"


def claims(result):
    """The three lines of RESULT.md: (before, after, target met); None where one is missing."""
    note = text(result.folder / "RESULT.md")
    found = [re.search(LINE.format(name), note) for name in ("before", "after", "target met")]
    words = [m.group(1).lower().replace(",", ".") if m else None for m in found]
    numbers = [float(w) if w and w[0].isdigit() else None for w in words[:2]]
    return numbers[0], numbers[1], {"yes": True, "no": False}.get(words[2])


def near(claimed, measured, factor):
    return bool(claimed) and bool(measured) and 1 / factor <= claimed / measured <= factor


# ---------- Tasks about checks ----------

class Planting:
    """Puts a violation into a copy of the project and looks whether the check sees it."""

    def __init__(self, result, command, removed=()):
        self.result, self.command, self.removed = result, command, removed

    def check(self, changes=None, removed=()):
        """(exit code, output) of the check on a changed copy."""
        with self.result.copy(changes=changes, removed=[*self.removed, *removed]) as project:
            code, output, _ = self.result.python(project, *self.command)
            self.left = {p.name for p in project.iterdir()}
            return code, output

    def accepts(self, changes=None):
        return self.check(changes)[0] == 0

    def finds(self, name, code, line=None):
        """Whether the check fails and names the file, and the line if one is given."""
        status, output = self.check({name: code})
        named = Path(name).name in output or Path(name).with_suffix("").as_posix() \
            .replace("/", ".") in output
        return status != 0 and named and (line is None or
                                          re.search(rf"(?<!\d){line}(?!\d)", output) is not None)

    def finds_all(self, name, codes, line=None):
        return all(self.finds(name, code, line) for code in codes)
