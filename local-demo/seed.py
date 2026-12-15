"""Seed the local SQLite database with demo users and sample CSV records."""

from __future__ import annotations

import csv
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from werkzeug.security import generate_password_hash

from db import (
    BASE_DIR,
    SLA_HOURS,
    format_ticket_ref,
    get_db_connection,
    init_db,
    utc_now_str,
)

DATA_DIR = BASE_DIR.parent / "data"
DEFAULT_DEMO_PASSWORD = os.getenv("DEMO_DEFAULT_PASSWORD", "HelpdeskDemo!2026")


def _slug_username(name_or_email: str) -> str:
    """Create a clean lowercase username from an email or full name."""
    base = name_or_email.split("@")[0].strip().lower()
    return "".join(ch if ch.isalnum() or ch in (".", "_") else "." for ch in base)


def _derive_created_date(due_date_str: str, priority: str) -> str:
    """Derive a realistic CreatedDate from DueDate minus the SLA target hours."""
    try:
        due_dt = datetime.fromisoformat(due_date_str.strip())
        hours = SLA_HOURS.get(priority, 24)
        return (due_dt - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return utc_now_str()


def seed_database(db_path: Optional[str | Path] = None) -> dict[str, int]:
    """Initialize schema and idempotently load demo users, technicians, tickets, and comments."""
    init_db(db_path)
    counts = {"users": 0, "technicians": 0, "tickets": 0, "comments": 0}

    with get_db_connection(db_path) as conn:
        # 1. Core demo users (Admin + Requesters)
        core_users = [
            ("admin", "admin.demo@example.com", "Alex Morgan (Admin)", "Admin"),
            ("demo.user", "demo.user@example.com", "Demo User", "Requester"),
            ("priya.nair", "priya.demo@example.com", "Priya Nair", "Requester"),
        ]
        for username, email, full_name, role in core_users:
            existing = conn.execute(
                "SELECT id FROM users WHERE username = ? OR email = ?;",
                (username, email),
            ).fetchone()
            if existing is None:
                conn.execute(
                    """
                    INSERT INTO users (username, email, full_name, password_hash, role)
                    VALUES (?, ?, ?, ?, ?);
                    """,
                    (
                        username,
                        email,
                        full_name,
                        generate_password_hash(DEFAULT_DEMO_PASSWORD),
                        role,
                    ),
                )
                counts["users"] += 1

        # 2. Technicians from data/Technicians.csv
        tech_csv = DATA_DIR / "Technicians.csv"
        if tech_csv.exists():
            with tech_csv.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    name = row["TechnicianName"].strip()
                    email = row["Email"].strip().lower()
                    specialization = (
                        row.get("Specialization") or row.get("Department") or "IT Support"
                    ).strip()
                    if "IsActive" in row:
                        is_active = 1 if (row.get("IsActive") or "").strip().lower() in ("true", "1", "yes") else 0
                    else:
                        is_active = 0 if (row.get("Availability") or "").strip().lower() == "offline" else 1
                    username = _slug_username(email)

                    user_row = conn.execute(
                        "SELECT id FROM users WHERE email = ?;", (email,)
                    ).fetchone()
                    if user_row is None:
                        cur = conn.execute(
                            """
                            INSERT INTO users (username, email, full_name, password_hash, role)
                            VALUES (?, ?, ?, ?, ?);
                            """,
                            (
                                username,
                                email,
                                name,
                                generate_password_hash(DEFAULT_DEMO_PASSWORD),
                                "Technician",
                            ),
                        )
                        user_id = cur.lastrowid
                        counts["users"] += 1
                    else:
                        user_id = user_row["id"]

                    tech_row = conn.execute(
                        "SELECT TechnicianID FROM technicians WHERE Email = ?;", (email,)
                    ).fetchone()
                    if tech_row is None:
                        conn.execute(
                            """
                            INSERT INTO technicians (UserID, TechnicianName, Email, Specialization, IsActive)
                            VALUES (?, ?, ?, ?, ?);
                            """,
                            (user_id, name, email, specialization, is_active),
                        )
                        counts["technicians"] += 1

        # 3. Tickets from data/Tickets.csv
        tickets_csv = DATA_DIR / "Tickets.csv"
        if tickets_csv.exists():
            with tickets_csv.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    title = row["Title"].strip()
                    existing_ticket = conn.execute(
                        "SELECT TicketID FROM tickets WHERE Title = ?;", (title,)
                    ).fetchone()
                    if existing_ticket is not None:
                        continue

                    requester_email = row["RequesterEmail"].strip().lower()
                    requester = conn.execute(
                        "SELECT id FROM users WHERE email = ?;", (requester_email,)
                    ).fetchone()
                    if requester is None:
                        requester = conn.execute(
                            "SELECT id FROM users WHERE role = 'Requester' LIMIT 1;"
                        ).fetchone()
                    created_by = requester["id"]

                    tech_name = (row.get("AssignedTechnicianName") or "").strip()
                    assigned_to = None
                    if tech_name:
                        tech_row = conn.execute(
                            "SELECT TechnicianID FROM technicians WHERE TechnicianName = ?;",
                            (tech_name,),
                        ).fetchone()
                        if tech_row is not None:
                            assigned_to = tech_row["TechnicianID"]

                    priority = row["Priority"].strip()
                    due_date = row["DueDate"].strip()
                    created_date = _derive_created_date(due_date, priority)
                    resolved_raw = (row.get("ResolvedOn") or "").strip()
                    resolved_date = resolved_raw if resolved_raw else None
                    rating_raw = (row.get("CSATRating") or "").strip()
                    csat_rating = int(rating_raw) if rating_raw.isdigit() else None
                    comment_raw = (row.get("CSATComment") or "").strip()
                    csat_comment = comment_raw if comment_raw else None

                    cur = conn.execute(
                        """
                        INSERT INTO tickets (
                            Title, Description, Category, Priority, Status,
                            CreatedBy, AssignedTo, CreatedDate, DueDate,
                            ResolvedDate, CSATRating, CSATComment
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                        """,
                        (
                            title,
                            row["Description"].strip(),
                            row["Category"].strip(),
                            priority,
                            row["Status"].strip(),
                            created_by,
                            assigned_to,
                            created_date,
                            due_date,
                            resolved_date,
                            csat_rating,
                            csat_comment,
                        ),
                    )
                    ticket_id = cur.lastrowid
                    conn.execute(
                        "UPDATE tickets SET TicketRef = ? WHERE TicketID = ?;",
                        (format_ticket_ref(ticket_id), ticket_id),
                    )
                    counts["tickets"] += 1

        # 4. Comments from data/Comments.csv
        comments_csv = DATA_DIR / "Comments.csv"
        if comments_csv.exists():
            with comments_csv.open("r", encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    ticket_title = row["TicketTitle"].strip()
                    comment_text = row["CommentText"].strip()
                    author_name = row["CommentedBy"].strip()
                    comment_date = row["CommentDate"].strip()

                    ticket_row = conn.execute(
                        "SELECT TicketID FROM tickets WHERE Title = ?;", (ticket_title,)
                    ).fetchone()
                    author_row = conn.execute(
                        "SELECT id FROM users WHERE full_name = ?;", (author_name,)
                    ).fetchone()
                    if ticket_row is None or author_row is None:
                        continue

                    existing_comment = conn.execute(
                        """
                        SELECT CommentID FROM comments
                        WHERE TicketID = ? AND Author = ? AND Comment = ?;
                        """,
                        (ticket_row["TicketID"], author_row["id"], comment_text),
                    ).fetchone()
                    if existing_comment is None:
                        conn.execute(
                            """
                            INSERT INTO comments (TicketID, Author, Comment, CreatedDate)
                            VALUES (?, ?, ?, ?);
                            """,
                            (
                                ticket_row["TicketID"],
                                author_row["id"],
                                comment_text,
                                comment_date,
                            ),
                        )
                        counts["comments"] += 1

        conn.commit()
    return counts


if __name__ == "__main__":
    inserted = seed_database()
    print(f"Seed complete: {inserted}")
