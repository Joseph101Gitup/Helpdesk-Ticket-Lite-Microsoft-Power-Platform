"""Priority-based SLA calculation and resolution duration helpers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Optional

from db import SLA_HOURS


def parse_timestamp(value: Optional[str]) -> Optional[datetime]:
    """Parse an ISO-8601 timestamp string into a naive UTC datetime."""
    if not value:
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1]
    try:
        dt = datetime.fromisoformat(cleaned)
    except ValueError:
        return None
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _format_delta(seconds: float) -> str:
    """Format a non-negative duration in seconds into a concise hours/minutes label."""
    total_minutes = int(abs(seconds) // 60)
    days, rem_minutes = divmod(total_minutes, 1440)
    hours, minutes = divmod(rem_minutes, 60)
    if days > 0:
        return f"{days}d {hours}h"
    if hours > 0:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"


def compute_sla_metrics(
    ticket: Mapping[str, Any], now: Optional[datetime] = None
) -> dict[str, Any]:
    """
    Compute SLA deadline status separately from actual resolution duration.

    - Active tickets (`New`, `Assigned`, `In Progress`) are flagged overdue when `DueDate < now`.
    - Resolved/Closed tickets record actual resolution hours (`ResolvedDate - CreatedDate`)
      and whether the target SLA (`ResolvedDate <= DueDate`) was met.
    """
    current_time = now or datetime.now(timezone.utc).replace(tzinfo=None)
    priority = ticket["Priority"]
    status = ticket["Status"]
    target_hours = SLA_HOURS.get(priority, 24)

    created_dt = parse_timestamp(ticket["CreatedDate"])
    due_dt = parse_timestamp(ticket["DueDate"])
    resolved_dt = parse_timestamp(ticket["ResolvedDate"])

    is_closed_or_resolved = status in ("Resolved", "Closed")

    actual_resolution_hours: Optional[float] = None
    if created_dt and resolved_dt:
        diff_hours = (resolved_dt - created_dt).total_seconds() / 3600.0
        actual_resolution_hours = round(max(diff_hours, 0.0), 2)

    is_overdue = False
    sla_met: Optional[bool] = None
    status_label = "On Track"
    badge_class = "sla-ok"

    if is_closed_or_resolved:
        if due_dt and resolved_dt:
            sla_met = resolved_dt <= due_dt
            if sla_met:
                status_label = "Met SLA"
                badge_class = "sla-ok"
            else:
                overdue_secs = (resolved_dt - due_dt).total_seconds()
                status_label = f"Breached by {_format_delta(overdue_secs)}"
                badge_class = "sla-overdue"
        else:
            status_label = "Completed"
            badge_class = "sla-ok"
    elif due_dt:
        remaining_secs = (due_dt - current_time).total_seconds()
        if remaining_secs < 0:
            is_overdue = True
            status_label = f"Overdue by {_format_delta(remaining_secs)}"
            badge_class = "sla-overdue"
        elif remaining_secs <= 3600:
            status_label = f"{_format_delta(remaining_secs)} left"
            badge_class = "sla-warning"
        else:
            status_label = f"{_format_delta(remaining_secs)} left"
            badge_class = "sla-ok"

    return {
        "target_hours": target_hours,
        "is_overdue": is_overdue,
        "sla_met": sla_met,
        "status_label": status_label,
        "badge_class": badge_class,
        "actual_resolution_hours": actual_resolution_hours,
    }
