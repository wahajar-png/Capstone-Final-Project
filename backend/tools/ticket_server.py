
import sqlite3
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Campus IT Ticket Server")

DATABASE = Path(__file__).resolve().parent / "tickets.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                issue TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


initialize_database()


@mcp.tool()
def create_support_ticket(issue: str, student_id: str):
    """Create and permanently store a campus IT support ticket."""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO tickets (student_id, issue)
            VALUES (?, ?)
            """,
            (student_id, issue)
        )

        ticket_number = cursor.lastrowid

        ticket = connection.execute(
            """
            SELECT * FROM tickets WHERE id = ?
            """,
            (ticket_number,)
        ).fetchone()

    return {
        "ticket_id": f"TICKET-{ticket['id']:03d}",
        "student_id": ticket["student_id"],
        "issue": ticket["issue"],
        "status": ticket["status"],
        "created_at": ticket["created_at"]
    }


@mcp.tool()
def get_support_tickets(student_id: str):
    """Find previously stored tickets belonging to a student."""

    with get_connection() as connection:
        tickets = connection.execute(
            """
            SELECT * FROM tickets
            WHERE student_id = ?
            ORDER BY id DESC
            """,
            (student_id,)
        ).fetchall()

    return [
        {
            "ticket_id": f"TICKET-{ticket['id']:03d}",
            "student_id": ticket["student_id"],
            "issue": ticket["issue"],
            "status": ticket["status"],
            "created_at": ticket["created_at"]
        }
        for ticket in tickets
    ]


if __name__ == "__main__":
    mcp.run()
