"""SQLite database connection, schema initialization, and SLA helpers."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SLA_HOURS: dict[str, int] = {
    "Critical": 2,
    "High": 4,
    "Medium": 24,
    "Low": 48,
}

VALID_CATEGORIES = ("Hardware", "Software", "Network", "Access", "Other")
VALID_PRIORITIES = ("Low", "Medium", "High", "Critical")
VALID_STATUSES = ("New", "Assigned", "In Progress", "Resolved", "Closed")
VALID_ROLES = ("Admin", "Technician", "Requester")


def get_database_path(db_path: Optional[str | Path] = None) -> Path:
    """Resolve the configured SQLite database file path."""
    raw_path = db_path or os.getenv("DATABASE_PATH", "instance/helpdesk.db")
    resolved = Path(raw_path)
    if not resolved.is_absolute():
        resolved = BASE_DIR / resolved
    resolved.parent.mkdir(parents=True, exist_ok=True)
    return resolved


def get_db_connection(db_path: Optional[str | Path] = None) -> sqlite3.Connection:
    """Open a SQLite connection with foreign-key enforcement and Row factory."""
    conn = sqlite3.connect(get_database_path(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def format_ticket_ref(ticket_id: int) -> str:
    """Generate a human-readable ticket reference such as HD-1001."""
    return f"HD-{1000 + ticket_id}"


def calculate_due_date(priority: str, created_dt: Optional[datetime] = None) -> str:
    """Calculate the ISO-8601 SLA due date string from creation time and priority."""
    base_dt = created_dt or datetime.now(timezone.utc).replace(tzinfo=None)
    hours = SLA_HOURS.get(priority, 24)
    due_dt = base_dt + timedelta(hours=hours)
    return due_dt.strftime("%Y-%m-%dT%H:%M:%S")


def utc_now_str() -> str:
    """Return the current UTC timestamp formatted consistently for SQLite storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None).strftime("%Y-%m-%dT%H:%M:%S")


def init_db(db_path: Optional[str | Path] = None) -> Path:
    """Create all tables, constraints, and indexes if they do not exist."""
    target_path = get_database_path(db_path)
    with get_db_connection(target_path) as conn:
        conn.executescript(
            """
            PRAGMA foreign_keys = ON;

            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('Admin', 'Technician', 'Requester'))
            );

            CREATE TABLE IF NOT EXISTS technicians (
                TechnicianID INTEGER PRIMARY KEY AUTOINCREMENT,
                UserID INTEGER NOT NULL UNIQUE,
                TechnicianName TEXT NOT NULL,
                Email TEXT NOT NULL UNIQUE,
                Specialization TEXT NOT NULL DEFAULT 'IT Support',
                IsActive INTEGER NOT NULL DEFAULT 1 CHECK (IsActive IN (0, 1)),
                FOREIGN KEY (UserID) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS tickets (
                TicketID INTEGER PRIMARY KEY AUTOINCREMENT,
                TicketRef TEXT UNIQUE,
                Title TEXT NOT NULL,
                Description TEXT NOT NULL,
                Category TEXT NOT NULL CHECK (Category IN ('Hardware', 'Software', 'Network', 'Access', 'Other')),
                Priority TEXT NOT NULL CHECK (Priority IN ('Low', 'Medium', 'High', 'Critical')),
                Status TEXT NOT NULL DEFAULT 'New' CHECK (Status IN ('New', 'Assigned', 'In Progress', 'Resolved', 'Closed')),
                CreatedBy INTEGER NOT NULL,
                AssignedTo INTEGER,
                CreatedDate TEXT NOT NULL,
                DueDate TEXT NOT NULL,
                ResolvedDate TEXT,
                CSATRating INTEGER CHECK (CSATRating IS NULL OR (CSATRating BETWEEN 1 AND 5)),
                CSATComment TEXT,
                FOREIGN KEY (CreatedBy) REFERENCES users(id),
                FOREIGN KEY (AssignedTo) REFERENCES technicians(TechnicianID)
            );

            CREATE TABLE IF NOT EXISTS comments (
                CommentID INTEGER PRIMARY KEY AUTOINCREMENT,
                TicketID INTEGER NOT NULL,
                Author INTEGER NOT NULL,
                Comment TEXT NOT NULL,
                CreatedDate TEXT NOT NULL,
                FOREIGN KEY (TicketID) REFERENCES tickets(TicketID) ON DELETE CASCADE,
                FOREIGN KEY (Author) REFERENCES users(id)
            );

            CREATE INDEX IF NOT EXISTS idx_tickets_created_by ON tickets(CreatedBy);
            CREATE INDEX IF NOT EXISTS idx_tickets_assigned_to ON tickets(AssignedTo);
            CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(Status);
            CREATE INDEX IF NOT EXISTS idx_comments_ticket ON comments(TicketID);
            """
        )
        conn.commit()
    return target_path


if __name__ == "__main__":
    initialized = init_db()
    print(f"Database initialized at: {initialized}")
