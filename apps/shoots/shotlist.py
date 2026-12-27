"""Planning a shot list: starter sets, what each post still misses, the day's time, order and packing list.

Everything here reads a shoot's shots; changes go through ``apps.shoots.services``.
"""

from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from apps.shoots.models import Shoot, Shot

Kind = Shot.Kind
Framing = Shot.Framing
Movement = Shot.Movement

# How long one shot usually takes on set, set-up included, when nobody has said otherwise.
MINUTES = {Kind.A_ROLL: 15, Kind.B_ROLL: 6, Kind.VOICE: 10, Kind.SOUND: 3, Kind.PHOTO: 8, "": 8}
WORDS_PER_MINUTE = 150
# People and light first, then the cutaways: the order inside one place.
KIND_ORDER = {Kind.A_ROLL: 0, Kind.B_ROLL: 1, Kind.PHOTO: 2, Kind.SOUND: 3, Kind.VOICE: 4, "": 5}

VIDEO_FORMATS = {"reel", "story", "video", "live"}
PHOTO_FORMATS = {"photo", "carousel"}

# Starter sets: what a post of this sort usually needs. ``{hook}`` is the post's hook or title.
STARTERS: dict[str, tuple[str, list[dict]]] = {
    "one": ("One shot", [{"description": "{hook}"}]),
    "talking": (
        "Someone to camera",
        [
            {"kind": Kind.A_ROLL, "description": "{hook}", "framing": Framing.MEDIUM, "script": True},
            {"kind": Kind.B_ROLL, "description": "Close-up of what they talk about", "framing": Framing.CLOSE},
            {"kind": Kind.B_ROLL, "description": "Hands at work", "framing": Framing.CLOSE},
            {"kind": Kind.B_ROLL, "description": "The place, wide", "framing": Framing.WIDE},
            {"kind": Kind.PHOTO, "description": "Cover photo", "priority": Shot.Priority.NICE},
        ],
    ),
    "voice": (
        "Voice-over",
        [
            {"kind": Kind.B_ROLL, "description": "{hook}", "framing": Framing.CLOSE},
            {"kind": Kind.B_ROLL, "description": "The process, start to finish", "framing": Framing.OVERHEAD},
            {"kind": Kind.B_ROLL, "description": "A detail, slowly", "framing": Framing.MACRO, "slow_motion": True},
            {"kind": Kind.B_ROLL, "description": "The finished result", "framing": Framing.MEDIUM},
            {"kind": Kind.VOICE, "description": "Voice-over", "script": True, "later": True},
        ],
    ),
    "steps": (
        "Step by step",
        [
            {"kind": Kind.B_ROLL, "description": "Everything laid out", "framing": Framing.OVERHEAD},
            {"kind": Kind.B_ROLL, "description": "{hook}", "framing": Framing.CLOSE},
            {"kind": Kind.B_ROLL, "description": "Each step from above", "framing": Framing.OVERHEAD},
            {"kind": Kind.SOUND, "description": "The sound of it, close"},
            {"kind": Kind.B_ROLL, "description": "The finished result", "framing": Framing.MEDIUM},
        ],
    ),
    "photos": (
        "Photos",
        [
            {"kind": Kind.PHOTO, "description": "{hook}", "framing": Framing.MEDIUM},
            {"kind": Kind.PHOTO, "description": "A detail, close", "framing": Framing.CLOSE},
            {"kind": Kind.PHOTO, "description": "With a person in it", "framing": Framing.WIDE},
        ],
    ),
}


def starter_choices() -> list[tuple[str, str]]:
    return [(key, label) for key, (label, _) in STARTERS.items()]


def default_starter(format: str) -> str:
    if format in PHOTO_FORMATS:
        return "photos"
    return "talking" if format in ("reel", "video") else "one"


def starter_shots(key: str, *, hook: str, script: str = "", format: str = "") -> list[dict]:
    """The fields of each shot in a starter set, filled in from the post's plan."""
    vertical = Shot.Orientation.VERTICAL if format in ("reel", "story") else ""
    made = []
    for spec in STARTERS.get(key, STARTERS["one"])[1]:
        fields = {k: v for k, v in spec.items() if k not in ("script", "description")}
        fields["description"] = spec["description"].replace("{hook}", hook)
        if spec.get("script"):
            fields["script"] = script
        if "kind" not in fields and format in PHOTO_FORMATS:
            fields["kind"] = Kind.PHOTO
        if fields.get("kind") not in (Kind.VOICE, Kind.SOUND) and vertical:
            fields["orientation"] = vertical
        made.append(fields)
    return made


# ── One shot ─────────────────────────────────────────────────────────────────


def speaking_seconds(script: str) -> int:
    return round(len(script.split()) * 60 / WORDS_PER_MINUTE)


def minutes_for(shot) -> int:
    return shot.minutes or MINUTES[shot.kind]


def place_of(shot, shoot: Shoot) -> str:
    """Where a shot happens. A shoot with one place needs no place on each shot."""
    if shot.location:
        return shot.location
    places = [str(p).strip() for p in shoot.locations if str(p).strip()]
    return places[0] if len(places) == 1 else ""


def how(shot) -> str:
    """How to film it, on one line: "close-up, push in, slow motion, vertical, 5 s"."""
    parts = [
        str(shot.get_framing_display()) if shot.framing else "",
        str(shot.get_movement_display()) if shot.movement else "",
        "Slow motion" if shot.slow_motion else "",
        str(shot.get_orientation_display()) if shot.orientation else "",
    ]
    line = [p[:1].lower() + p[1:] for p in parts if p]
    if shot.seconds:
        line.append(f"{shot.seconds} s")
    return ", ".join(line)


def needs_of(shot) -> list[str]:
    return [n.strip() for n in re.split(r"[,\n]", shot.needs) if n.strip()]


# ── The whole list ───────────────────────────────────────────────────────────


def kinds(shots) -> list[dict]:
    """How many of each type, in a fixed order, for the small counts beside a title."""
    count = Counter(s.kind for s in shots)
    return [{"kind": k.value, "label": k.label, "n": count[k.value]} for k in Kind if count[k.value]]


def gaps(shots) -> list[str]:
    """What a post's shots still miss, in plain words."""
    have = {s.kind for s in shots}
    found = []
    if have & {Kind.A_ROLL, Kind.VOICE} and Kind.B_ROLL not in have:
        found.append("No b-roll to cut to")
    if any(not s.kind for s in shots):
        found.append("Some shots have no type")
    return found


def by_post(shots) -> list[dict]:
    """The list as posts: each with its shots and what it still misses. Shots for no post come last."""
    groups: dict = {}
    for shot in shots:
        groups.setdefault(shot.post_id, {"post": shot.post, "shots": []})["shots"].append(shot)
    loose = groups.pop(None, None)
    out = [*groups.values(), *([loose] if loose else [])]
    for group in out:
        group["kinds"] = kinds(group["shots"])
        group["gaps"] = gaps(group["shots"]) if group["post"] else []
    return out


def by_place(shots, shoot) -> list[dict]:
    """The list in filming order: one group per place, so nobody walks back and forth. "Later" comes last."""
    groups: dict[str, dict] = {}
    later = []
    for shot in shots:
        if shot.later:
            later.append(shot)
            continue
        place = place_of(shot, shoot)
        groups.setdefault(place.lower(), {"place": place, "later": False, "shots": []})["shots"].append(shot)
    out = list(groups.values())
    if later:
        out.append({"place": "", "later": True, "shots": later})
    for group in out:
        group["label"] = duration(sum(minutes_for(s) for s in group["shots"]))
    return out


def spoken(shots) -> list:
    """Everything somebody has to say: written lines, and voice-overs still to be written."""
    return [s for s in shots if s.script.strip() or s.kind == Kind.VOICE]


def time_plan(shoot, shots) -> dict:
    """Minutes the list needs on the day against the minutes booked (``None`` without a wrap time)."""
    needed = sum(minutes_for(s) for s in shots if not s.later and s.status != Shot.Status.SKIPPED)
    booked = None
    if shoot.wrap_time:
        span = datetime.combine(shoot.date, shoot.wrap_time) - datetime.combine(shoot.date, shoot.call_time)
        booked = max(0, int(span.total_seconds() // 60))
    over = max(0, needed - booked) if booked is not None else 0
    return {"needed": needed, "booked": booked, "over": over}


def packing(shoot, shots) -> list[dict]:
    """What to bring: the shoot's equipment, then each shot's props with the shots that use them."""
    items: dict[str, dict] = {}
    for name in shoot.equipment:
        if str(name).strip():
            items.setdefault(str(name).strip().lower(), {"name": str(name).strip(), "codes": []})
    for shot in shots:
        for name in needs_of(shot):
            items.setdefault(name.lower(), {"name": name[:1].upper() + name[1:], "codes": []})["codes"].append(
                shot.code
            )
    return list(items.values())


def tidy_order(shoot, shots) -> list:
    """A sensible filming order: place by place (as first listed), must-haves before extras, people before details."""
    listed = {str(p).strip().lower(): i for i, p in enumerate(shoot.locations)}
    first_seen: dict[str, int] = {}
    for shot in shots:
        first_seen.setdefault(place_of(shot, shoot).lower(), len(first_seen))

    def key(shot):
        place = place_of(shot, shoot).lower()
        return (
            shot.later,
            not place,
            listed.get(place, len(listed) + first_seen[place]),
            shot.priority != Shot.Priority.MUST,
            KIND_ORDER[shot.kind],
            shot.position,
        )

    return sorted(shots, key=key)


def duration(minutes: int) -> str:
    """90 → "1 h 30 min"."""
    hours, rest = divmod(int(minutes), 60)
    return " ".join(p for p in (f"{hours} h" if hours else "", f"{rest} min" if rest or not hours else "") if p)
