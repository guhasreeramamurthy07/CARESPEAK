
import sqlite3
import uuid
from datetime import datetime, timezone

DATABASE = "carespeak.db"


def create_escalation(question: str, language: str = "English"):
    if not question.strip():
        raise ValueError("Please enter your question.")

    ticket_id = str(uuid.uuid4())[:8].upper()
    created_at = datetime.now(timezone.utc).isoformat()

    connection = sqlite3.connect(DATABASE)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS escalations (
                ticket_id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                language TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute(
            """
            INSERT INTO escalations
            (ticket_id, question, language, status, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                ticket_id,
                question.strip(),
                language,
                "Pending review",
                created_at
            )
        )

        connection.commit()

        return {
            "ticket_id": ticket_id,
            "status": "Pending review",
            "created_at": created_at,
            "message": (
                "Your question has been saved for care-team review "
                "in the CARESPEAK prototype."
            )
        }

    finally:
        connection.close()


def get_all_escalations():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    try:
        rows = connection.execute("""
            SELECT ticket_id, question, language, status, created_at
            FROM escalations
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def update_escalation_status(ticket_id: str, status: str):
    if status not in ["Pending review", "Reviewed"]:
        raise ValueError("Invalid status.")

    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.execute(
            """
            UPDATE escalations
            SET status = ?
            WHERE ticket_id = ?
            """,
            (status, ticket_id)
        )

        connection.commit()

        if cursor.rowcount == 0:
            return None

        return {
            "ticket_id": ticket_id,
            "status": status,
            "message": "Ticket status updated successfully."
        }

    finally:
        connection.close()


def get_escalation_analytics():
    connection = sqlite3.connect(DATABASE)

    try:
        total = connection.execute(
            "SELECT COUNT(*) FROM escalations"
        ).fetchone()[0]

        pending = connection.execute(
            "SELECT COUNT(*) FROM escalations WHERE status = ?",
            ("Pending review",)
        ).fetchone()[0]

        languages = connection.execute("""
            SELECT language, COUNT(*)
            FROM escalations
            GROUP BY language
        """).fetchall()

        return {
            "total_escalations": total,
            "pending_escalations": pending,
            "reviewed_escalations": total - pending,
            "language_breakdown": {
                language: count for language, count in languages
            }
        }

    finally:
        connection.close()
