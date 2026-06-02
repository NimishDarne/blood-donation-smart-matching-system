"""Shared pytest fixtures."""

from __future__ import annotations

import pytest

import app.database.connection as connection_module
from app.database.init_db import initialize_database


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    """Give every test an isolated SQLite database."""
    database_path = tmp_path / "test.db"
    monkeypatch.setattr(connection_module, "DATABASE_PATH", database_path)
    initialize_database(database_path)
    return database_path
