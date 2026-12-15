"""Authentication helpers and role-based access control (RBAC) decorators."""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable, Mapping, Optional

from flask import abort, g, redirect, request, session, url_for


def login_user(user_row: Mapping[str, Any]) -> None:
    """Persist authenticated user identity and role in the Flask session."""
    session.clear()
    session["user_id"] = user_row["id"]
    session["role"] = user_row["role"]
    session["username"] = user_row["username"]
    session["full_name"] = user_row["full_name"]


def logout_user() -> None:
    """Clear the current user session."""
    session.clear()


def login_required(view: Callable[..., Any]) -> Callable[..., Any]:
    """Require an authenticated user in `g.user`, redirecting otherwise."""

    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        if g.get("user") is None:
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def roles_required(*allowed_roles: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Restrict route access to specific user roles with HTTP 403 enforcement."""

    def decorator(view: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            user = g.get("user")
            if user is None:
                return redirect(url_for("login", next=request.path))
            if user["role"] not in allowed_roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator


def can_access_ticket(user: Mapping[str, Any], ticket: Mapping[str, Any]) -> bool:
    """Enforce row-level ticket visibility/interaction permissions per role."""
    role = user["role"]
    if role == "Admin":
        return True
    if role == "Technician":
        tech_id: Optional[int] = user["technician_id"]
        return tech_id is not None and ticket["AssignedTo"] == tech_id
    if role == "Requester":
        return ticket["CreatedBy"] == user["id"]
    return False
