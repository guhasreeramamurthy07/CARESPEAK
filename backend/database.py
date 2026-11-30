
import sqlite3
from pathlib import Path

# Store the database in the backend folder,
# regardless of the terminal's current directory.
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "carespeak.db"


def get_db_connection():
    """Create a secure, consistently configured SQLite connection."""

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    # Enforce foreign-key constraints.
    connection.execute("PRAGMA foreign_keys = ON")

    # Wait briefly if another operation is writing.
    connection.execute("PRAGMA busy_timeout = 10000")

    return connection
