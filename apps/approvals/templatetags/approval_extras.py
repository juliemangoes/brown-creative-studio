"""Template helpers for the approval-workflow UI."""

from django import template

register = template.Library()

# Presentation metadata per editorial status (tone + label), kept here so every approval surface (publish tab, composer
# panel, client portal) renders an identical badge from one source.
#
# Brown Creative Studio (CHANGES.md): a tone names one of the shared ``.status``
# colours, which follow the light and dark themes. Colour carries meaning (warning = waiting on
# someone, info = scheduled or in flight, success = approved or live, danger =
# rejected or failed, neutral = parked), and the label always says it in words.


def _meta(label, tone):
    return {"label": label, "tone": tone}


STATUS_META = {
    "draft": _meta("Draft", "neutral"),
    "pending_review": _meta("Pending review", "warning"),
    "pending_client": _meta("Pending client", "warning"),
    "approved": _meta("Approved", "success"),
    "changes_requested": _meta("Changes requested", "warning"),
    "rejected": _meta("Rejected", "danger"),
    "scheduled": _meta("Scheduled", "info"),
    "publishing": _meta("Publishing", "info"),
    "published": _meta("Published", "success"),
    "partially_published": _meta("Partially published", "warning"),
    "failed": _meta("Failed", "danger"),
    "on_hold": _meta("Hold requested", "neutral"),
    "manual_action": _meta("Manual action needed", "warning"),
}


@register.inclusion_tag("approvals/partials/_status_badge.html")
def status_badge(status):
    """Render the editorial status (coloured mark + label) for *status*."""
    return {"meta": STATUS_META.get(status, STATUS_META["draft"])}
