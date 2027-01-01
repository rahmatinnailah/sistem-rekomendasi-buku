from contextlib import closing
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def initialize_database(database_path: str | Path) -> None:
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS request_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    requested_at TEXT NOT NULL,
                    operation TEXT NOT NULL,
                    status_code INTEGER NOT NULL,
                    result_count INTEGER NOT NULL
                )
                """
            )


def record_request(
    database_path: str | Path,
    operation: str,
    status_code: int,
    result_count: int,
) -> None:
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO request_log (
                    requested_at, operation, status_code, result_count
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    datetime.now(timezone.utc).isoformat(),
                    operation,
                    status_code,
                    result_count,
                ),
            )
