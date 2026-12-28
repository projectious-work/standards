"""Reads tasks from a JSON file and validates them."""

import re
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    TypeAdapter,
    ValidationError,
)

from starter_app.core import Task


class TaskFileError(Exception):
    """The task file is missing or not valid."""


_HOUR_AND_MINUTE = "([01][0-9]|2[0-3]):[0-5][0-9]"
_RFC_3339 = re.compile(
    "[0-9]{4}-[0-9]{2}-[0-9]{2}T"
    f"{_HOUR_AND_MINUTE}:[0-5][0-9]([.][0-9]+)?(Z|[+-]{_HOUR_AND_MINUTE})"
)


def _parse_time(value: object) -> datetime:
    """Read a time with its zone. Pydantic alone would also accept numbers and dates."""
    if not isinstance(value, str) or not _RFC_3339.fullmatch(value):
        raise ValueError("needs a time with a zone, such as 2026-01-05T09:00:00Z")
    try:
        return datetime.fromisoformat(value).astimezone(UTC).replace(microsecond=0)
    except OverflowError as error:
        raise ValueError("is outside the years 1 to 9999") from error


class _TaskRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    title: str = Field(pattern=r"^\P{Cc}+$")  # one line, no control characters
    due: Annotated[datetime, BeforeValidator(_parse_time)]


_RECORDS = TypeAdapter(list[_TaskRecord])


class JsonTaskFile:
    """A task source in one JSON file."""

    def __init__(self, path: Path) -> None:
        """Remember the path; the file is read on each call."""
        self._path = path

    def tasks(self) -> Sequence[Task]:
        """Return the tasks of the file.

        Raises:
            TaskFileError: if the file cannot be read or breaks the format.
        """
        try:
            records = _RECORDS.validate_json(self._path.read_bytes())
        except OSError as error:
            raise TaskFileError(f"{self._path}: cannot be read ({error.strerror})") from error
        except ValidationError as error:
            first = error.errors()[0]
            place = ".".join(str(part) for part in first["loc"]) or "file"
            raise TaskFileError(f"{self._path}: {place}: {first['msg']}") from error
        return [Task(record.title, record.due) for record in records]
