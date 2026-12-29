"""The command with real files."""

from pathlib import Path

import pytest

from starter_app.cli import FILE_VARIABLE, main


@pytest.fixture
def file(tmp_path: Path) -> Path:
    """A task file that does not exist yet."""
    return tmp_path / "tasks.json"


def test_prints_due_tasks_oldest_first(file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Times are compared and printed in UTC; equal ones keep the order of the file."""
    file.write_text(
        """[
            {"title": "Second", "due": "2020-01-02T09:00:00Z"},
            {"title": "Third", "due": "2020-01-02T11:00:00.75+02:00"},
            {"title": "First", "due": "0999-01-01T09:00:00Z"},
            {"title": "Far", "due": "2999-01-01T09:00:00Z"}
        ]""",
        encoding="utf-8",
    )
    assert main([str(file)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "0999-01-01T09:00:00Z  First",
        "2020-01-02T09:00:00Z  Second",
        "2020-01-02T09:00:00Z  Third",
    ]


@pytest.mark.parametrize(
    ("content", "cause"),
    [
        ('[{"title": "Report", "due": "2020-01-01T09:00:00"}]', "0.due"),
        ('[{"title": "Report", "due": "2020-02-30T09:00:00Z"}]', "0.due"),
        ('[{"title": "Report", "due": "0001-01-01T00:00:00+01:00"}]', "0.due"),
        ('[{"title": "Report", "due": 1577869200}]', "0.due"),
        ('[{"title": "", "due": "2020-01-01T09:00:00Z"}]', "0.title"),
        ('[{"title": "a\\nb", "due": "2020-01-01T09:00:00Z"}]', "0.title"),
        ('[{"title": "Report", "due": "2020-01-01T09:00:00Z", "done": true}]', "0.done"),
        ("no JSON", "file"),
    ],
)
def test_names_the_invalid_place(
    file: Path, capsys: pytest.CaptureFixture[str], content: str, cause: str
) -> None:
    """An invalid file gives exit code 1, the place of the error, and no output."""
    file.write_text(content, encoding="utf-8")
    assert main([str(file)]) == 1
    printed = capsys.readouterr()
    assert printed.out == ""
    assert f"tasks.json: {cause}: " in printed.err


def test_missing_file(file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A missing file gives exit code 1 and its path."""
    assert main([str(file)]) == 1
    assert "tasks.json: cannot be read" in capsys.readouterr().err


def test_file_from_the_environment(file: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Without an operand, the variable names the file. An empty list is valid."""
    file.write_text("[]", encoding="utf-8")
    monkeypatch.setenv(FILE_VARIABLE, str(file))
    assert main([]) == 0


@pytest.mark.parametrize("arguments", [[], ["one", "two"]])
def test_usage_error(monkeypatch: pytest.MonkeyPatch, arguments: list[str]) -> None:
    """No file at all, or two, is a usage error."""
    monkeypatch.setenv(FILE_VARIABLE, "")
    with pytest.raises(SystemExit) as stopped:
        main(arguments)
    assert stopped.value.code == 2
