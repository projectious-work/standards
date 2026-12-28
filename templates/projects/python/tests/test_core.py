"""The rules, without files."""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from starter_app.core import Task, due_tasks

NOW = datetime(2026, 1, 5, 12, tzinfo=UTC)


class _Fixed:
    def __init__(self, *tasks: Task) -> None:
        self._tasks = tasks

    def tasks(self) -> Sequence[Task]:
        return self._tasks


def test_due_tasks_come_oldest_first() -> None:
    """A task that is due now counts; a later one does not."""
    now = Task("now", NOW)
    old = Task("old", NOW - timedelta(days=1))
    later = Task("later", NOW + timedelta(seconds=1))
    assert due_tasks(_Fixed(now, later, old), NOW) == [old, now]
