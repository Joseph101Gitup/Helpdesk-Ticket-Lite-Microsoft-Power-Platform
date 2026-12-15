"""End-to-end and RBAC tests for the Helpdesk Ticket Lite Flask application."""

from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

LOCAL_DEMO_DIR = Path(__file__).resolve().parents[1]
if str(LOCAL_DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DEMO_DIR))

from app import create_app  # noqa: E402
from db import get_db_connection  # noqa: E402
from seed import DEFAULT_DEMO_PASSWORD, seed_database  # noqa: E402
from sla import compute_sla_metrics  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_app.db"
    seed_database(db_file)
    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "SECRET_KEY": "test-secret-key",
        }
    )
    app.config["TEST_DB_PATH"] = db_file
    with app.test_client() as test_client:
        yield test_client


def _login(client, username: str, password: str = DEFAULT_DEMO_PASSWORD, follow_redirects: bool = False):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=follow_redirects,
    )


def _logout(client):
    return client.post("/logout", follow_redirects=False)


def test_successful_login_and_role_redirection(client) -> None:
    resp_admin = _login(client, "admin")
    assert resp_admin.status_code == 302
    assert resp_admin.headers["Location"].endswith("/dashboard")
    _logout(client)

    resp_tech = _login(client, "rahul.demo")
    assert resp_tech.status_code == 302
    assert resp_tech.headers["Location"].endswith("/technician")
    _logout(client)

    resp_req = _login(client, "demo.user")
    assert resp_req.status_code == 302
    assert resp_req.headers["Location"].endswith("/dashboard")


def test_invalid_login_rejected(client) -> None:
    resp = _login(client, "admin", "WrongPassword!")
    assert resp.status_code == 401
    assert b"Invalid username/email or password." in resp.data

    # Protected route should still redirect to login
    dash = client.get("/dashboard")
    assert dash.status_code == 302
    assert "/login" in dash.headers["Location"]


def test_create_ticket_validation_and_sla(client) -> None:
    _login(client, "demo.user")

    bad = client.post(
        "/tickets/create",
        data={"title": "ab", "description": "x", "category": "Hardware", "priority": "High"},
    )
    assert bad.status_code == 400
    assert b"Title is required" in bad.data

    good = client.post(
        "/tickets/create",
        data={
            "title": "Monitor flickering on desk 12",
            "description": "External monitor flickers every few minutes when docked.",
            "category": "Hardware",
            "priority": "Critical",
        },
        follow_redirects=True,
    )
    assert good.status_code == 200
    assert b"Monitor flickering on desk 12" in good.data
    assert b"New" in good.data

    db_path = client.application.config["TEST_DB_PATH"]
    with get_db_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM tickets WHERE Title = ?;", ("Monitor flickering on desk 12",)
        ).fetchone()
        assert row is not None
        assert row["Status"] == "New"
        assert row["TicketRef"].startswith("HD-")
        created = datetime.fromisoformat(row["CreatedDate"])
        due = datetime.fromisoformat(row["DueDate"])
        assert due - created == timedelta(hours=2)


def test_ticket_listing_search_and_filtering(client) -> None:
    _login(client, "admin")

    resp_all = client.get("/tickets")
    assert resp_all.status_code == 200
    assert b"Wi-Fi not working" in resp_all.data

    resp_search = client.get("/tickets?q=Wi-Fi")
    assert resp_search.status_code == 200
    assert b"Wi-Fi not working" in resp_search.data
    assert b"Password reset" not in resp_search.data

    resp_filter = client.get("/tickets?status=Resolved&priority=High")
    assert resp_filter.status_code == 200
    assert b"VPN connection issue" in resp_filter.data
    assert b"Outlook not opening" not in resp_filter.data

    resp_cat = client.get("/tickets?category=Access")
    assert resp_cat.status_code == 200
    assert b"Password reset" in resp_cat.data


def test_admin_assigns_technician_and_technician_updates_status_and_comments(client) -> None:
    db_path = client.application.config["TEST_DB_PATH"]
    with get_db_connection(db_path) as conn:
        ticket = conn.execute(
            "SELECT TicketID FROM tickets WHERE Title = ?;", ("Laptop not booting",)
        ).fetchone()
        tech = conn.execute(
            "SELECT TechnicianID FROM technicians WHERE TechnicianName = ?;", ("Arun Kumar",)
        ).fetchone()
        ticket_id = ticket["TicketID"]
        tech_id = tech["TechnicianID"]

    # Admin assigns ticket
    _login(client, "admin")
    assign_resp = client.post(
        f"/tickets/{ticket_id}/assign",
        data={"technician_id": str(tech_id), "priority": "High", "status": "Assigned"},
        follow_redirects=True,
    )
    assert assign_resp.status_code == 200
    assert b"assigned to Arun Kumar" in assign_resp.data
    _logout(client)

    # Assigned technician views workspace, comments, moves to In Progress, then Resolved
    _login(client, "arun.demo")
    ws = client.get("/technician")
    assert ws.status_code == 200
    assert b"Laptop not booting" in ws.data

    comment_resp = client.post(
        f"/tickets/{ticket_id}/comment",
        data={"comment": "Replaced faulty power adapter and verified POST."},
        follow_redirects=True,
    )
    assert comment_resp.status_code == 200
    assert b"Replaced faulty power adapter and verified POST." in comment_resp.data

    prog_resp = client.post(
        f"/tickets/{ticket_id}/status",
        data={"status": "In Progress"},
        follow_redirects=True,
    )
    assert prog_resp.status_code == 200
    assert b"updated to In Progress" in prog_resp.data

    res_resp = client.post(
        f"/tickets/{ticket_id}/status",
        data={"status": "Resolved"},
        follow_redirects=True,
    )
    assert res_resp.status_code == 200
    assert b"updated to Resolved" in res_resp.data

    with get_db_connection(db_path) as conn:
        updated = conn.execute(
            "SELECT Status, ResolvedDate FROM tickets WHERE TicketID = ?;", (ticket_id,)
        ).fetchone()
        assert updated["Status"] == "Resolved"
        assert updated["ResolvedDate"] is not None


def test_feedback_submission_and_duplicate_prevention(client) -> None:
    _login(client, "demo.user")

    # Create a new ticket -> cannot submit feedback while status is New
    client.post(
        "/tickets/create",
        data={
            "title": "Docking station USB failure",
            "description": "USB ports on docking station stopped detecting devices.",
            "category": "Hardware",
            "priority": "Medium",
        },
    )
    db_path = client.application.config["TEST_DB_PATH"]
    with get_db_connection(db_path) as conn:
        ticket_id = conn.execute(
            "SELECT TicketID FROM tickets WHERE Title = ?;",
            ("Docking station USB failure",),
        ).fetchone()["TicketID"]
        tech_id = conn.execute(
            "SELECT TechnicianID FROM technicians LIMIT 1;"
        ).fetchone()["TechnicianID"]

    early_fb = client.post(
        f"/tickets/{ticket_id}/feedback",
        data={"rating": "5", "csat_comment": "Too early"},
    )
    assert early_fb.status_code == 400
    assert b"only be submitted after the ticket is resolved" in early_fb.data
    _logout(client)

    # Admin assigns and resolves the ticket
    _login(client, "admin")
    client.post(
        f"/tickets/{ticket_id}/assign",
        data={"technician_id": str(tech_id), "priority": "Medium", "status": "Resolved"},
    )
    _logout(client)

    # Requester submits feedback once
    _login(client, "demo.user")
    first_fb = client.post(
        f"/tickets/{ticket_id}/feedback",
        data={"rating": "5", "csat_comment": "Fast turnaround!"},
        follow_redirects=True,
    )
    assert first_fb.status_code == 200
    assert b"Fast turnaround!" in first_fb.data

    # Duplicate submission blocked
    dup_fb = client.post(
        f"/tickets/{ticket_id}/feedback",
        data={"rating": "1", "csat_comment": "Overwrite attempt"},
    )
    assert dup_fb.status_code == 400
    assert b"already been submitted" in dup_fb.data


def test_rbac_and_unauthorized_access_restrictions(client) -> None:
    db_path = client.application.config["TEST_DB_PATH"]
    with get_db_connection(db_path) as conn:
        demo_ticket_id = conn.execute(
            "SELECT TicketID FROM tickets WHERE Title = ?;", ("Wi-Fi not working",)
        ).fetchone()["TicketID"]  # Assigned to Rahul Thomas, created by Demo User

    # 1. Another requester (priya.nair) cannot view/comment/rate Demo User's ticket or access admin/tech routes
    _login(client, "priya.nair")
    assert client.get(f"/tickets/{demo_ticket_id}").status_code == 403
    assert client.post(f"/tickets/{demo_ticket_id}/comment", data={"comment": "Snooping"}).status_code == 403
    assert client.get(f"/tickets/{demo_ticket_id}/feedback").status_code == 403
    assert client.get(f"/tickets/{demo_ticket_id}/assign").status_code == 403
    assert client.get("/technician").status_code == 403
    assert client.get("/technicians").status_code == 403
    assert client.get("/analytics").status_code == 403
    _logout(client)

    # 2. Another technician (arun.demo) cannot view/update Rahul's assigned ticket or access admin routes
    _login(client, "arun.demo")
    assert client.get(f"/tickets/{demo_ticket_id}").status_code == 403
    assert client.post(f"/tickets/{demo_ticket_id}/status", data={"status": "Resolved"}).status_code == 403
    assert client.get(f"/tickets/{demo_ticket_id}/assign").status_code == 403
    assert client.get("/technicians").status_code == 403
    assert client.get("/analytics").status_code == 403
    _logout(client)

    # 3. Assigned technician (rahul.demo) cannot set unauthorized status like 'Closed' or 'New'
    _login(client, "rahul.demo")
    bad_status = client.post(
        f"/tickets/{demo_ticket_id}/status",
        data={"status": "Closed"},
    )
    assert bad_status.status_code == 400


def test_end_to_end_lifecycle_updates_admin_analytics(client) -> None:
    # 1. Requester creates ticket
    _login(client, "priya.nair")
    client.post(
        "/tickets/create",
        data={
            "title": "SSO login loop on ERP portal",
            "description": "Browser redirects repeatedly after MFA prompt.",
            "category": "Access",
            "priority": "High",
        },
    )
    _logout(client)

    db_path = client.application.config["TEST_DB_PATH"]
    with get_db_connection(db_path) as conn:
        ticket_id = conn.execute(
            "SELECT TicketID FROM tickets WHERE Title = ?;",
            ("SSO login loop on ERP portal",),
        ).fetchone()["TicketID"]
        neha_id = conn.execute(
            "SELECT TechnicianID FROM technicians WHERE TechnicianName = ?;",
            ("Neha Mathew",),
        ).fetchone()["TechnicianID"]

    # 2. Admin assigns technician
    _login(client, "admin")
    client.post(
        f"/tickets/{ticket_id}/assign",
        data={"technician_id": str(neha_id), "priority": "High", "status": "Assigned"},
    )
    _logout(client)

    # 3. Technician comments and resolves
    _login(client, "neha.demo")
    client.post(
        f"/tickets/{ticket_id}/comment",
        data={"comment": "Cleared stale SAML group claim and verified sign-in."},
    )
    client.post(f"/tickets/{ticket_id}/status", data={"status": "In Progress"})
    client.post(f"/tickets/{ticket_id}/status", data={"status": "Resolved"})
    _logout(client)

    # 4. Requester submits CSAT
    _login(client, "priya.nair")
    client.post(
        f"/tickets/{ticket_id}/feedback",
        data={"rating": "5", "csat_comment": "Issue resolved promptly."},
    )
    _logout(client)

    # 5. Admin inspects analytics
    _login(client, "admin")
    analytics_resp = client.get("/analytics")
    assert analytics_resp.status_code == 200
    assert b"Helpdesk Analytics" in analytics_resp.data
    assert b"Neha Mathew" in analytics_resp.data


def test_sla_metrics_overdue_and_resolution_duration() -> None:
    now = datetime(2026, 12, 15, 15, 0, 0)

    overdue_ticket = {
        "Priority": "Critical",
        "Status": "In Progress",
        "CreatedDate": "2026-12-15T10:00:00",
        "DueDate": "2026-12-15T12:00:00",
        "ResolvedDate": None,
    }
    overdue_sla = compute_sla_metrics(overdue_ticket, now=now)
    assert overdue_sla["is_overdue"] is True
    assert overdue_sla["actual_resolution_hours"] is None
    assert "Overdue by" in overdue_sla["status_label"]

    resolved_ticket = {
        "Priority": "High",
        "Status": "Resolved",
        "CreatedDate": "2026-12-15T10:00:00",
        "DueDate": "2026-12-15T14:00:00",
        "ResolvedDate": "2026-12-15T12:30:00",
    }
    resolved_sla = compute_sla_metrics(resolved_ticket, now=now)
    assert resolved_sla["is_overdue"] is False
    assert resolved_sla["sla_met"] is True
    assert resolved_sla["actual_resolution_hours"] == 2.5
    assert resolved_sla["status_label"] == "Met SLA"
