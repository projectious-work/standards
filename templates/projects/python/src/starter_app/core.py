"""The rules. This module knows no files and no command line."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class Task:
    """Something to do until a point in time, which carries its time zone."""

    title: str
    due: datetime


class TaskSource(Protocol):
    """Where the tasks come from."""

    def tasks(self) -> Sequence[Task]:
        """Return all tasks, in any order."""
        ...


def due_tasks(source: TaskSource, now: datetime) -> list[Task]:
    """Return the tasks that are due at `now`, the oldest first."""
    return sorted((task for task in source.tasks() if task.due <= now), key=lambda task: task.due)
