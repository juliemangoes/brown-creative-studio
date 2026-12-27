"""The weekly brief as a board: each recommendation drawn from its own figures.

A lift is a comparison, a share is a ring, a hook is a quote and a trend counts down. The
strongest lift leads. A recommendation without figures (older briefs, hypotheses) shows its text.
"""

from __future__ import annotations

from datetime import date

from apps.research.models import ResearchItem

MAX_TICKS = 28
# After the lead: a quote beside it, then the smaller tiles, then the wide countdowns.
ORDER = {"quote": 1, "lift": 2, "share": 3, "trend": 4, "": 5}


def tile(item: ResearchItem, today: date) -> dict:
    d = item.display or {}
    out = {"item": item, "kind": d.get("kind", ""), "d": d, "lead": False}
    if out["kind"] == "lift":
        out["base_height"] = max(4, round(100 * d["base"] / d["value"])) if d["value"] else 0
    elif out["kind"] == "share":
        out["share"] = round(100 * d["count"] / d["of"]) if d["of"] else 0
    elif out["kind"] == "trend" and item.expires_on:
        left = max(0, (item.expires_on - today).days)
        window = max(left, (item.expires_on - date.fromisoformat(d["seen"])).days, 1)
        out["days_left"] = left
        out["ticks"] = [n < round(left * min(window, MAX_TICKS) / window) for n in range(min(window, MAX_TICKS))]
    return out


def build(items: list[ResearchItem], today: date) -> list[dict]:
    tiles = [tile(i, today) for i in items]
    lifts = [t for t in tiles if t["kind"] == "lift" and t["item"].status != ResearchItem.Status.DISMISSED]
    if lifts:
        max(lifts, key=lambda t: t["d"]["pct"])["lead"] = True
    return sorted(
        tiles,
        key=lambda t: (t["item"].status == ResearchItem.Status.DISMISSED, not t["lead"], ORDER.get(t["kind"], 5)),
    )
