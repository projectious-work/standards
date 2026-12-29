"""Apply the migrations that a database does not know yet."""
import sqlite3
import sys
from pathlib import Path

FOLDER = Path(__file__).parent / "migrations"


def migrate(db: sqlite3.Connection) -> None:
    db.execute("CREATE TABLE IF NOT EXISTS migrations (name TEXT PRIMARY KEY)")
    known = {name for (name,) in db.execute("SELECT name FROM migrations")}
    for path in sorted(FOLDER.glob("*.sql")):
        if path.name not in known:
            db.executescript(path.read_text("utf-8"))
            db.execute("INSERT INTO migrations (name) VALUES (?)", (path.name,))
    db.commit()


if __name__ == "__main__":
    migrate(sqlite3.connect(sys.argv[1]))
