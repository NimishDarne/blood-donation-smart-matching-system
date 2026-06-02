"""Create the SQLite schema."""

from app.database.init_db import initialize_database
from app.utils.config import DATABASE_PATH


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized at {DATABASE_PATH}")
