"""Unit tests for SQLite schema initialization and CSV database seeding."""

from __future__ import annotations

import sqlite3
from pathlib import Path
import sys

import pytest
from werkzeug.security import check_password_hash

LOCAL_DEMO_DIR = Path(__file__).resolve().parents[1]
if str(LOCAL_DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DEMO_DIR))

from db import calculate_due_date, format_ticket_ref, get_db_connection, init_db  # noqa: E402
from seed import DEFAULT_DEMO_PASSWORD, seed_database  # noqa: E402


def test_init_db_enables_foreign_keys_and_creates_tables(tmp_path: Path) -> None:
    db_file = tmp_path / "test_helpdesk.db"
    init_db(db_file)

    with get_db_connection(db_file) as conn:
        fk_status = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        assert fk_status == 1

        tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table';"
            ).fetchall()
        }
        assert {"users", "technicians", "tickets", "comments"}.issubset(tables)

        # Verify foreign key constraint rejects invalid CreatedBy user reference
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                """
                INSERT INTO tickets (
                    Title, Description, Category, Priority, Status,
                    CreatedBy, CreatedDate, DueDate
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    "Orphan ticket",
                    "Should fail FK",
                    "Hardware",
                    "High",
                    "New",
                    99999,
                    "2026-12-15T10:00:00",
                    "2026-12-15T14:00:00",
                ),
            )


def test_seed_database_loads_users_csv_and_is_idempotent(tmp_path: Path) -> None:
    db_file = tmp_path / "seeded_helpdesk.db"
    first_counts = seed_database(db_file)
    second_counts = seed_database(db_file)

    assert first_counts["users"] == 7  # 1 admin + 2 requesters + 4 technicians
    assert first_counts["technicians"] == 4
    assert first_counts["tickets"] == 8
    assert first_counts["comments"] == 3
    assert second_counts == {"users": 0, "technicians": 0, "tickets": 0, "comments": 0}

    with get_db_connection(db_file) as conn:
        admin = conn.execute(
            "SELECT * FROM users WHERE username = ?;", ("admin",)
        ).fetchone()
        assert admin is not None
        assert admin["role"] == "Admin"
        assert admin["password_hash"] != DEFAULT_DEMO_PASSWORD
        assert check_password_hash(admin["password_hash"], DEFAULT_DEMO_PASSWORD)

        tickets = conn.execute("SELECT TicketID, TicketRef FROM tickets;").fetchall()
        assert len(tickets) == 8
        for row in tickets:
            assert row["TicketRef"] == format_ticket_ref(row["TicketID"])


def test_sla_due_date_calculation() -> None:
    from datetime import datetime

    base = datetime(2026, 12, 15, 10, 0, 0)
    assert calculate_due_date("Critical", base) == "2026-12-15T12:00:00"
    assert calculate_due_date("High", base) == "2026-12-15T14:00:00"
    assert calculate_due_date("Medium", base) == "2026-12-16T10:00:00"
    assert calculate_due_date("Low", base) == "2026-12-17T10:00:00"
