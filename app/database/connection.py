"""SQLite connection helpers."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.utils.config import DATABASE_PATH, ensure_runtime_directories


def get_connection(database_path: Path | str | None = None) -> sqlite3.Connection:
    """Return a SQLite connection configured for dictionary-like rows."""
    ensure_runtime_directories()
    path = str(database_path or DATABASE_PATH)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def database_session(
    database_path: Path | str | None = None,
) -> Iterator[sqlite3.Connection]:
    """Commit a transaction on success and roll it back on failure."""
    connection = get_connection(database_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
