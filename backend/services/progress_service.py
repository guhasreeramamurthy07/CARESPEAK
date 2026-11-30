
import sqlite3
import uuid
from datetime import datetime, timezone

DATABASE = "carespeak.db"


def initialize_progress_table():
    connection = sqlite3.connect(DATABASE)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS recovery_tasks (
                task_id TEXT PRIMARY KEY,
                task_name TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        connection.commit()
    finally:
        connection.close()


def add_recovery_task(task_name: str, description: str = ""):

    if not task_name.strip():
        raise ValueError("Task name cannot be empty.")

    task_id = str(uuid.uuid4())[:8].upper()
    created_at = datetime.now(timezone.utc).isoformat()

    connection = sqlite3.connect(DATABASE)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS recovery_tasks (
                task_id TEXT PRIMARY KEY,
                task_name TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            INSERT INTO recovery_tasks
            (task_id, task_name, description, status, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            task_id,
            task_name.strip(),
            description.strip(),
            "Pending",
            created_at
        ))

        connection.commit()

        return {
            "task_id": task_id,
            "task_name": task_name.strip(),
            "description": description.strip(),
            "status": "Pending",
            "created_at": created_at
        }

    finally:
        connection.close()


def get_recovery_tasks():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        rows = connection.execute("""
            SELECT * FROM recovery_tasks
            ORDER BY created_at ASC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def update_recovery_task(task_id: str, status: str):

    if status not in ["Pending", "Completed"]:
        raise ValueError("Invalid task status.")

    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.execute("""
            UPDATE recovery_tasks
            SET status = ?
            WHERE task_id = ?
        """, (status, task_id))

        connection.commit()

        if cursor.rowcount == 0:
            return None

        return {
            "task_id": task_id,
            "status": status
        }

    finally:
        connection.close()


def get_progress_summary():

    connection = sqlite3.connect(DATABASE)

    try:
        total = connection.execute(
            "SELECT COUNT(*) FROM recovery_tasks"
        ).fetchone()[0]

        completed = connection.execute(
            "SELECT COUNT(*) FROM recovery_tasks WHERE status = ?",
            ("Completed",)
        ).fetchone()[0]

        percentage = round(
            (completed / total) * 100, 2
        ) if total else 0

        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": total - completed,
            "completion_percentage": percentage
        }

    finally:
        connection.close()
