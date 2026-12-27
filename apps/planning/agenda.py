"""The calendar on phones: a small month (or week) of dots over a day-by-day list.

The calendar views already hold the platform posts of each day; this groups them into
one row per post, so a post going to three platforms is one row and not three.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date
from typing import Any

from apps.design_system.templatetags.ds import STATUS_TONES


def _tone(status: str) -> str:
    return STATUS_TONES["post"].get(status, (status, "neutral"))[1]


def day_rows(platform_posts: Iterable, tz) -> list[dict[str, Any]]:
    """One row per post and time, with its platforms and its distinct statuses."""
    rows: dict[tuple, dict[str, Any]] = {}
    for pp in platform_posts:
        at = pp.effective_at.astimezone(tz)
        row = rows.setdefault(
            (pp.post_id, at), {"post": pp.post, "time": at.strftime("%H:%M"), "platforms": [], "statuses": []}
        )
        platform = pp.social_account.get_platform_display()
        if platform not in row["platforms"]:
            row["platforms"].append(platform)
        if pp.status not in row["statuses"]:
            row["statuses"].append(pp.status)
    for row in rows.values():
        row["tone"] = _tone(row["statuses"][0])
    return list(rows.values())


def build_agenda(days: list[dict[str, Any]], today: date, tz) -> dict[str, Any]:
    """``days``: dicts with ``date``, ``posts`` (all of them) and optionally ``outside``, ``events``, ``holidays``."""
    out = []
    for day in days:
        rows = day_rows(day["posts"], tz)
        out.append(
            {
                "date": day["date"],
                "outside": day.get("outside", False),
                "is_today": day["date"] == today,
                "is_past": day["date"] < today,
                "rows": rows,
                "dots": [row["tone"] for row in rows[:3]],
                "events": day.get("events", []),
                "holidays": day.get("holidays", []),
            }
        )
    inside = [d for d in out if not d["outside"]]
    # Open on today; in another period, on its first day with something in it.
    start = next((d for d in inside if d["is_today"]), None) or next((d for d in inside if d["rows"]), inside[0])
    return {"days": out, "start": start["date"]}
