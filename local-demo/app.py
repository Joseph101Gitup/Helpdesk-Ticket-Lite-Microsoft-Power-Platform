"""Helpdesk Ticket Lite – Local Flask + SQLite Reference Application."""

from __future__ import annotations

import os
import secrets
from datetime import datetime
from typing import Any, Optional

from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from auth import (
    can_access_ticket,
    login_required,
    login_user,
    logout_user,
    roles_required,
)
from db import (
    BASE_DIR,
    VALID_CATEGORIES,
    VALID_PRIORITIES,
    VALID_STATUSES,
    calculate_due_date,
    format_ticket_ref,
    get_db_connection,
    init_db,
    utc_now_str,
)
from sla import compute_sla_metrics, parse_timestamp

load_dotenv(BASE_DIR / ".env")


def _is_safe_next_url(target: Optional[str]) -> bool:
    """Allow only local relative redirect paths to prevent open redirects."""
    return bool(target and target.startswith("/") and not target.startswith("//"))


def _role_home_endpoint(role: str) -> str:
    """Return the default landing endpoint for each user role."""
    if role == "Technician":
        return "technician_workspace"
    return "dashboard"


def create_app(test_config: Optional[dict[str, Any]] = None) -> Flask:
    """Application factory for Helpdesk Ticket Lite."""
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )

    configured_secret = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    app.config.from_mapping(
        SECRET_KEY=configured_secret,
        DATABASE_PATH=os.getenv("DATABASE_PATH", "instance/helpdesk.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    init_db(app.config["DATABASE_PATH"])

    def get_db():
        if "db" not in g:
            g.db = get_db_connection(app.config["DATABASE_PATH"])
        return g.db

    @app.teardown_appcontext
    def close_db(_exc: Optional[BaseException]) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.before_request
    def load_logged_in_user() -> None:
        user_id = session.get("user_id")
        if user_id is None:
            g.user = None
            return
        row = get_db().execute(
            """
            SELECT u.id, u.username, u.email, u.full_name, u.role,
                   t.TechnicianID AS technician_id
            FROM users u
            LEFT JOIN technicians t ON t.UserID = u.id
            WHERE u.id = ?;
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            session.clear()
            g.user = None
        else:
            g.user = row

    def _enrich_ticket(row: Any) -> dict[str, Any]:
        item = dict(row)
        item["sla"] = compute_sla_metrics(item)
        return item

    def _fetch_ticket_by_id(ticket_id: int) -> Optional[Any]:
        return get_db().execute(
            """
            SELECT t.*,
                   req.full_name AS RequesterName,
                   req.email AS RequesterEmail,
                   tech.TechnicianName AS AssignedTechnicianName,
                   tech.Email AS AssignedTechnicianEmail
            FROM tickets t
            JOIN users req ON req.id = t.CreatedBy
            LEFT JOIN technicians tech ON tech.TechnicianID = t.AssignedTo
            WHERE t.TicketID = ?;
            """,
            (ticket_id,),
        ).fetchone()

    def _build_role_ticket_filter(user: Any) -> tuple[str, list[Any]]:
        role = user["role"]
        if role == "Admin":
            return "1 = 1", []
        if role == "Technician":
            if user["technician_id"] is None:
                return "1 = 0", []
            return "t.AssignedTo = ?", [user["technician_id"]]
        return "t.CreatedBy = ?", [user["id"]]

    @app.route("/")
    def index():
        if g.user is None:
            return redirect(url_for("login"))
        return redirect(url_for(_role_home_endpoint(g.user["role"])))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.user is not None and request.method == "GET":
            return redirect(url_for(_role_home_endpoint(g.user["role"])))

        if request.method == "POST":
            identifier = (request.form.get("username") or "").strip().lower()
            password = request.form.get("password") or ""
            next_url = request.form.get("next") or request.args.get("next")

            if not identifier or not password:
                flash("Username/email and password are required.", "danger")
                return render_template("login.html", next_url=next_url), 401

            user = get_db().execute(
                """
                SELECT id, username, email, full_name, password_hash, role
                FROM users
                WHERE LOWER(username) = ? OR LOWER(email) = ?;
                """,
                (identifier, identifier),
            ).fetchone()

            if user is None or not check_password_hash(user["password_hash"], password):
                flash("Invalid username/email or password.", "danger")
                return render_template("login.html", next_url=next_url), 401

            login_user(user)
            flash(f"Welcome back, {user['full_name']} ({user['role']}).", "success")
            if _is_safe_next_url(next_url):
                return redirect(next_url)
            return redirect(url_for(_role_home_endpoint(user["role"])))

        return render_template("login.html", next_url=request.args.get("next", ""))

    @app.route("/logout", methods=["POST", "GET"])
    def logout():
        logout_user()
        flash("You have been signed out.", "info")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        scope_sql, scope_params = _build_role_ticket_filter(g.user)
        rows = get_db().execute(
            f"""
            SELECT t.*,
                   req.full_name AS RequesterName,
                   tech.TechnicianName AS AssignedTechnicianName
            FROM tickets t
            JOIN users req ON req.id = t.CreatedBy
            LEFT JOIN technicians tech ON tech.TechnicianID = t.AssignedTo
            WHERE {scope_sql}
            ORDER BY t.CreatedDate DESC, t.TicketID DESC;
            """,
            scope_params,
        ).fetchall()

        tickets = [_enrich_ticket(r) for r in rows]
        stats = {
            "total": len(tickets),
            "new": sum(1 for t in tickets if t["Status"] == "New"),
            "assigned": sum(1 for t in tickets if t["Status"] == "Assigned"),
            "in_progress": sum(1 for t in tickets if t["Status"] == "In Progress"),
            "resolved": sum(1 for t in tickets if t["Status"] == "Resolved"),
            "closed": sum(1 for t in tickets if t["Status"] == "Closed"),
            "high_critical": sum(
                1
                for t in tickets
                if t["Priority"] in ("High", "Critical")
                and t["Status"] not in ("Resolved", "Closed")
            ),
            "overdue": sum(1 for t in tickets if t["sla"]["is_overdue"]),
        }

        by_category = [
            {"label": cat, "count": sum(1 for t in tickets if t["Category"] == cat)}
            for cat in VALID_CATEGORIES
        ]
        by_priority = [
            {"label": prio, "count": sum(1 for t in tickets if t["Priority"] == prio)}
            for prio in VALID_PRIORITIES
        ]

        return render_template(
            "dashboard.html",
            stats=stats,
            by_category=by_category,
            by_priority=by_priority,
            recent_tickets=tickets[:6],
        )

    @app.route("/tickets")
    @login_required
    def list_tickets():
        scope_sql, scope_params = _build_role_ticket_filter(g.user)
        clauses = [scope_sql]
        params: list[Any] = list(scope_params)

        q = (request.args.get("q") or "").strip()
        status = (request.args.get("status") or "").strip()
        priority = (request.args.get("priority") or "").strip()
        category = (request.args.get("category") or "").strip()
        sort = (request.args.get("sort") or "desc").strip().lower()

        if q:
            clauses.append(
                "(LOWER(t.Title) LIKE ? OR LOWER(COALESCE(t.TicketRef, '')) LIKE ? OR CAST(t.TicketID AS TEXT) = ?)"
            )
            like_val = f"%{q.lower()}%"
            params.extend([like_val, like_val, q])

        if status in VALID_STATUSES:
            clauses.append("t.Status = ?")
            params.append(status)

        if priority in VALID_PRIORITIES:
            clauses.append("t.Priority = ?")
            params.append(priority)

        if category in VALID_CATEGORIES:
            clauses.append("t.Category = ?")
            params.append(category)

        order_dir = "ASC" if sort == "asc" else "DESC"
        where_clause = " AND ".join(clauses)

        rows = get_db().execute(
            f"""
            SELECT t.*,
                   req.full_name AS RequesterName,
                   tech.TechnicianName AS AssignedTechnicianName
            FROM tickets t
            JOIN users req ON req.id = t.CreatedBy
            LEFT JOIN technicians tech ON tech.TechnicianID = t.AssignedTo
            WHERE {where_clause}
            ORDER BY t.CreatedDate {order_dir}, t.TicketID {order_dir};
            """,
            params,
        ).fetchall()

        tickets = [_enrich_ticket(r) for r in rows]
        return render_template(
            "tickets.html",
            tickets=tickets,
            filters={
                "q": q,
                "status": status,
                "priority": priority,
                "category": category,
                "sort": "asc" if sort == "asc" else "desc",
            },
            categories=VALID_CATEGORIES,
            priorities=VALID_PRIORITIES,
            statuses=VALID_STATUSES,
        )

    @app.route("/tickets/create", methods=["GET", "POST"])
    @login_required
    def create_ticket():
        if request.method == "POST":
            title = (request.form.get("title") or "").strip()
            description = (request.form.get("description") or "").strip()
            category = (request.form.get("category") or "").strip()
            priority = (request.form.get("priority") or "").strip()

            errors: list[str] = []
            if len(title) < 3:
                errors.append("Title is required and must be at least 3 characters.")
            if len(description) < 5:
                errors.append("Description is required and must be at least 5 characters.")
            if category not in VALID_CATEGORIES:
                errors.append("Please select a valid category.")
            if priority not in VALID_PRIORITIES:
                errors.append("Please select a valid priority.")

            if errors:
                for err in errors:
                    flash(err, "danger")
                return (
                    render_template(
                        "create_ticket.html",
                        categories=VALID_CATEGORIES,
                        priorities=VALID_PRIORITIES,
                        form_data=request.form,
                    ),
                    400,
                )

            created_date = utc_now_str()
            due_date = calculate_due_date(priority, parse_timestamp(created_date))

            db = get_db()
            cur = db.execute(
                """
                INSERT INTO tickets (
                    Title, Description, Category, Priority, Status,
                    CreatedBy, CreatedDate, DueDate
                )
                VALUES (?, ?, ?, ?, 'New', ?, ?, ?);
                """,
                (title, description, category, priority, g.user["id"], created_date, due_date),
            )
            ticket_id = cur.lastrowid
            ticket_ref = format_ticket_ref(ticket_id)
            db.execute(
                "UPDATE tickets SET TicketRef = ? WHERE TicketID = ?;",
                (ticket_ref, ticket_id),
            )
            db.commit()

            flash(
                f"Ticket {ticket_ref} created with status New. SLA due: {due_date} UTC.",
                "success",
            )
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))

        return render_template(
            "create_ticket.html",
            categories=VALID_CATEGORIES,
            priorities=VALID_PRIORITIES,
            form_data={},
        )

    @app.route("/tickets/<int:ticket_id>")
    @login_required
    def ticket_detail(ticket_id: int):
        row = _fetch_ticket_by_id(ticket_id)
        if row is None:
            abort(404)
        if not can_access_ticket(g.user, row):
            abort(403)

        ticket = _enrich_ticket(row)
        comments = get_db().execute(
            """
            SELECT c.*, u.full_name AS AuthorName, u.role AS AuthorRole
            FROM comments c
            JOIN users u ON u.id = c.Author
            WHERE c.TicketID = ?
            ORDER BY c.CreatedDate ASC, c.CommentID ASC;
            """,
            (ticket_id,),
        ).fetchall()

        return render_template(
            "ticket_detail.html",
            ticket=ticket,
            comments=comments,
            statuses=VALID_STATUSES,
        )

    @app.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
    @login_required
    def add_comment(ticket_id: int):
        row = _fetch_ticket_by_id(ticket_id)
        if row is None:
            abort(404)
        if not can_access_ticket(g.user, row):
            abort(403)

        comment_text = (request.form.get("comment") or "").strip()
        if not comment_text:
            flash("Comment cannot be empty.", "danger")
            return redirect(url_for("ticket_detail", ticket_id=ticket_id)), 400

        db = get_db()
        db.execute(
            """
            INSERT INTO comments (TicketID, Author, Comment, CreatedDate)
            VALUES (?, ?, ?, ?);
            """,
            (ticket_id, g.user["id"], comment_text, utc_now_str()),
        )
        db.commit()
        flash("Comment added to ticket.", "success")
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    @app.route("/tickets/<int:ticket_id>/assign", methods=["GET", "POST"])
    @roles_required("Admin")
    def assign_ticket(ticket_id: int):
        row = _fetch_ticket_by_id(ticket_id)
        if row is None:
            abort(404)

        db = get_db()
        technicians = db.execute(
            """
            SELECT TechnicianID, TechnicianName, Email, Specialization, IsActive
            FROM technicians
            WHERE IsActive = 1
            ORDER BY TechnicianName ASC;
            """
        ).fetchall()

        if request.method == "POST":
            tech_id_raw = (request.form.get("technician_id") or "").strip()
            new_priority = (request.form.get("priority") or row["Priority"]).strip()
            new_status = (request.form.get("status") or "").strip()

            if not tech_id_raw.isdigit():
                flash("Please select a valid technician.", "danger")
                return (
                    render_template(
                        "assign_ticket.html",
                        ticket=_enrich_ticket(row),
                        technicians=technicians,
                        priorities=VALID_PRIORITIES,
                        statuses=VALID_STATUSES,
                    ),
                    400,
                )

            tech = db.execute(
                "SELECT * FROM technicians WHERE TechnicianID = ? AND IsActive = 1;",
                (int(tech_id_raw),),
            ).fetchone()
            if tech is None:
                flash("Selected technician does not exist or is inactive.", "danger")
                return (
                    render_template(
                        "assign_ticket.html",
                        ticket=_enrich_ticket(row),
                        technicians=technicians,
                        priorities=VALID_PRIORITIES,
                        statuses=VALID_STATUSES,
                    ),
                    400,
                )

            if new_priority not in VALID_PRIORITIES:
                flash("Invalid priority selected.", "danger")
                return redirect(url_for("assign_ticket", ticket_id=ticket_id)), 400

            if not new_status:
                new_status = "Assigned" if row["Status"] == "New" else row["Status"]
            if new_status not in VALID_STATUSES:
                flash("Invalid status selected.", "danger")
                return redirect(url_for("assign_ticket", ticket_id=ticket_id)), 400

            due_date = row["DueDate"]
            if new_priority != row["Priority"]:
                created_dt = parse_timestamp(row["CreatedDate"]) or datetime.utcnow()
                due_date = calculate_due_date(new_priority, created_dt)

            resolved_date = row["ResolvedDate"]
            if new_status in ("Resolved", "Closed") and not resolved_date:
                resolved_date = utc_now_str()

            db.execute(
                """
                UPDATE tickets
                SET AssignedTo = ?, Priority = ?, Status = ?, DueDate = ?, ResolvedDate = ?
                WHERE TicketID = ?;
                """,
                (
                    tech["TechnicianID"],
                    new_priority,
                    new_status,
                    due_date,
                    resolved_date,
                    ticket_id,
                ),
            )
            db.commit()

            flash(
                f"Ticket {row['TicketRef']} assigned to {tech['TechnicianName']}. "
                f"Simulated notification dispatched to {tech['Email']}.",
                "success",
            )
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))

        return render_template(
            "assign_ticket.html",
            ticket=_enrich_ticket(row),
            technicians=technicians,
            priorities=VALID_PRIORITIES,
            statuses=VALID_STATUSES,
        )

    @app.route("/technician")
    @roles_required("Technician", "Admin")
    def technician_workspace():
        db = get_db()
        if g.user["role"] == "Technician":
            if g.user["technician_id"] is None:
                rows = []
            else:
                rows = db.execute(
                    """
                    SELECT t.*,
                           req.full_name AS RequesterName,
                           tech.TechnicianName AS AssignedTechnicianName
                    FROM tickets t
                    JOIN users req ON req.id = t.CreatedBy
                    LEFT JOIN technicians tech ON tech.TechnicianID = t.AssignedTo
                    WHERE t.AssignedTo = ?
                    ORDER BY CASE WHEN t.Status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END,
                             t.DueDate ASC;
                    """,
                    (g.user["technician_id"],),
                ).fetchall()
        else:
            rows = db.execute(
                """
                SELECT t.*,
                       req.full_name AS RequesterName,
                       tech.TechnicianName AS AssignedTechnicianName
                FROM tickets t
                JOIN users req ON req.id = t.CreatedBy
                LEFT JOIN technicians tech ON tech.TechnicianID = t.AssignedTo
                WHERE t.AssignedTo IS NOT NULL
                ORDER BY CASE WHEN t.Status IN ('Resolved', 'Closed') THEN 1 ELSE 0 END,
                         t.DueDate ASC;
                """
            ).fetchall()

        tickets = [_enrich_ticket(r) for r in rows]
        return render_template("technician_workspace.html", tickets=tickets)

    @app.route("/tickets/<int:ticket_id>/status", methods=["POST"])
    @roles_required("Technician", "Admin")
    def update_ticket_status(ticket_id: int):
        row = _fetch_ticket_by_id(ticket_id)
        if row is None:
            abort(404)

        if g.user["role"] == "Technician":
            if g.user["technician_id"] is None or row["AssignedTo"] != g.user["technician_id"]:
                abort(403)
            allowed_statuses = ("In Progress", "Resolved")
        else:
            allowed_statuses = VALID_STATUSES

        new_status = (request.form.get("status") or "").strip()
        if new_status not in allowed_statuses:
            flash(
                f"Status '{new_status}' is not permitted for your role.",
                "danger",
            )
            return redirect(url_for("ticket_detail", ticket_id=ticket_id)), 400

        resolved_date = row["ResolvedDate"]
        if new_status in ("Resolved", "Closed") and not resolved_date:
            resolved_date = utc_now_str()
        elif new_status in ("New", "Assigned", "In Progress") and g.user["role"] == "Admin":
            resolved_date = None

        db = get_db()
        db.execute(
            "UPDATE tickets SET Status = ?, ResolvedDate = ? WHERE TicketID = ?;",
            (new_status, resolved_date, ticket_id),
        )
        db.commit()

        flash(f"Ticket {row['TicketRef']} updated to {new_status}.", "success")
        next_target = request.form.get("next")
        if _is_safe_next_url(next_target):
            return redirect(next_target)
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    @app.route("/tickets/<int:ticket_id>/feedback", methods=["GET", "POST"])
    @login_required
    def submit_feedback(ticket_id: int):
        row = _fetch_ticket_by_id(ticket_id)
        if row is None:
            abort(404)
        if row["CreatedBy"] != g.user["id"]:
            abort(403)

        ticket = _enrich_ticket(row)
        is_resolved = ticket["Status"] in ("Resolved", "Closed")
        already_submitted = ticket["CSATRating"] is not None

        if request.method == "POST":
            if not is_resolved:
                flash("Feedback can only be submitted after the ticket is resolved.", "warning")
                return (
                    render_template(
                        "feedback.html",
                        ticket=ticket,
                        is_resolved=is_resolved,
                        already_submitted=already_submitted,
                    ),
                    400,
                )
            if already_submitted:
                flash("Feedback has already been submitted for this ticket.", "warning")
                return (
                    render_template(
                        "feedback.html",
                        ticket=ticket,
                        is_resolved=is_resolved,
                        already_submitted=already_submitted,
                    ),
                    400,
                )

            rating_raw = (request.form.get("rating") or "").strip()
            csat_comment = (request.form.get("csat_comment") or "").strip() or None
            if not rating_raw.isdigit() or not (1 <= int(rating_raw) <= 5):
                flash("Please choose a valid satisfaction rating from 1 to 5.", "danger")
                return (
                    render_template(
                        "feedback.html",
                        ticket=ticket,
                        is_resolved=is_resolved,
                        already_submitted=already_submitted,
                    ),
                    400,
                )

            db = get_db()
            db.execute(
                """
                UPDATE tickets
                SET CSATRating = ?, CSATComment = ?
                WHERE TicketID = ? AND CSATRating IS NULL;
                """,
                (int(rating_raw), csat_comment, ticket_id),
            )
            db.commit()

            flash("Thank you! Your satisfaction feedback has been recorded.", "success")
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))

        return render_template(
            "feedback.html",
            ticket=ticket,
            is_resolved=is_resolved,
            already_submitted=already_submitted,
        )

    @app.route("/analytics")
    @roles_required("Admin")
    def analytics():
        db = get_db()
        rows = db.execute(
            """
            SELECT t.*, tech.TechnicianName AS AssignedTechnicianName
            FROM tickets t
            LEFT JOIN technicians tech ON tech.TechnicianID = t.AssignedTo;
            """
        ).fetchall()
        tickets = [_enrich_ticket(r) for r in rows]

        total_tickets = len(tickets)
        open_tickets = sum(1 for t in tickets if t["Status"] not in ("Resolved", "Closed"))
        resolved_tickets = sum(1 for t in tickets if t["Status"] in ("Resolved", "Closed"))

        # Exclude unresolved tickets when computing actual average resolution hours
        resolution_durations = [
            t["sla"]["actual_resolution_hours"]
            for t in tickets
            if t["Status"] in ("Resolved", "Closed")
            and t["sla"]["actual_resolution_hours"] is not None
        ]
        avg_resolution_hours = (
            round(sum(resolution_durations) / len(resolution_durations), 2)
            if resolution_durations
            else None
        )

        csat_ratings = [t["CSATRating"] for t in tickets if t["CSATRating"] is not None]
        avg_csat = round(sum(csat_ratings) / len(csat_ratings), 2) if csat_ratings else None

        sla_evaluated = [t["sla"]["sla_met"] for t in tickets if t["sla"]["sla_met"] is not None]
        sla_compliance_pct = (
            round(100.0 * sum(1 for met in sla_evaluated if met) / len(sla_evaluated), 1)
            if sla_evaluated
            else None
        )
        active_overdue = sum(1 for t in tickets if t["sla"]["is_overdue"])

        by_category = [
            {"label": c, "count": sum(1 for t in tickets if t["Category"] == c)}
            for c in VALID_CATEGORIES
        ]
        by_priority = [
            {"label": p, "count": sum(1 for t in tickets if t["Priority"] == p)}
            for p in VALID_PRIORITIES
        ]
        by_status = [
            {"label": s, "count": sum(1 for t in tickets if t["Status"] == s)}
            for s in VALID_STATUSES
        ]

        tech_rows = db.execute(
            "SELECT TechnicianID, TechnicianName, Specialization, IsActive FROM technicians ORDER BY TechnicianName;"
        ).fetchall()
        technician_workload = []
        for tech in tech_rows:
            assigned = [t for t in tickets if t["AssignedTo"] == tech["TechnicianID"]]
            tech_resolved_hrs = [
                t["sla"]["actual_resolution_hours"]
                for t in assigned
                if t["Status"] in ("Resolved", "Closed")
                and t["sla"]["actual_resolution_hours"] is not None
            ]
            technician_workload.append(
                {
                    "name": tech["TechnicianName"],
                    "specialization": tech["Specialization"],
                    "is_active": bool(tech["IsActive"]),
                    "total": len(assigned),
                    "open": sum(
                        1 for t in assigned if t["Status"] not in ("Resolved", "Closed")
                    ),
                    "resolved": sum(
                        1 for t in assigned if t["Status"] in ("Resolved", "Closed")
                    ),
                    "avg_hours": (
                        round(sum(tech_resolved_hrs) / len(tech_resolved_hrs), 2)
                        if tech_resolved_hrs
                        else None
                    ),
                }
            )

        return render_template(
            "analytics.html",
            summary={
                "total": total_tickets,
                "open": open_tickets,
                "resolved": resolved_tickets,
                "avg_resolution_hours": avg_resolution_hours,
                "avg_csat": avg_csat,
                "csat_count": len(csat_ratings),
                "sla_compliance_pct": sla_compliance_pct,
                "active_overdue": active_overdue,
            },
            by_category=by_category,
            by_priority=by_priority,
            by_status=by_status,
            technician_workload=technician_workload,
        )

    @app.route("/technicians", methods=["GET", "POST"])
    @roles_required("Admin")
    def manage_technicians():
        db = get_db()
        if request.method == "POST":
            action = request.form.get("action") or "create"
            if action == "toggle":
                tech_id_raw = (request.form.get("technician_id") or "").strip()
                if tech_id_raw.isdigit():
                    db.execute(
                        "UPDATE technicians SET IsActive = CASE WHEN IsActive = 1 THEN 0 ELSE 1 END WHERE TechnicianID = ?;",
                        (int(tech_id_raw),),
                    )
                    db.commit()
                    flash("Technician availability updated.", "success")
                return redirect(url_for("manage_technicians"))

            name = (request.form.get("name") or "").strip()
            email = (request.form.get("email") or "").strip().lower()
            specialization = (request.form.get("specialization") or "IT Support").strip()
            password = request.form.get("password") or ""

            if not name or not email or "@" not in email or len(password) < 6:
                flash(
                    "Technician name, valid email, and password (6+ chars) are required.",
                    "danger",
                )
                return redirect(url_for("manage_technicians")), 400

            existing = db.execute(
                "SELECT id FROM users WHERE LOWER(email) = ?;", (email,)
            ).fetchone()
            if existing is not None:
                flash("A user with that email already exists.", "danger")
                return redirect(url_for("manage_technicians")), 400

            username = email.split("@")[0]
            cur = db.execute(
                """
                INSERT INTO users (username, email, full_name, password_hash, role)
                VALUES (?, ?, ?, ?, 'Technician');
                """,
                (username, email, name, generate_password_hash(password)),
            )
            db.execute(
                """
                INSERT INTO technicians (UserID, TechnicianName, Email, Specialization, IsActive)
                VALUES (?, ?, ?, ?, 1);
                """,
                (cur.lastrowid, name, email, specialization),
            )
            db.commit()
            flash(f"Technician {name} added.", "success")
            return redirect(url_for("manage_technicians"))

        technicians = db.execute(
            """
            SELECT tech.*,
                   COUNT(t.TicketID) AS AssignedCount
            FROM technicians tech
            LEFT JOIN tickets t ON t.AssignedTo = tech.TechnicianID
            GROUP BY tech.TechnicianID
            ORDER BY tech.TechnicianName ASC;
            """
        ).fetchall()
        return render_template("technicians.html", technicians=technicians)

    @app.errorhandler(403)
    def forbidden(_error):
        return (
            render_template(
                "error.html",
                code=403,
                title="Access Denied",
                message="You do not have permission to view or perform this action.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(_error):
        return (
            render_template(
                "error.html",
                code=404,
                title="Not Found",
                message="The requested ticket or page could not be found.",
            ),
            404,
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
