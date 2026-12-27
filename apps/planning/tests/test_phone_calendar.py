"""The calendar on phones: one row per post, opening on today, in the client's time zone, one client at a time."""

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from django.db.models import F
from django.urls import reverse
from django.utils import timezone

from apps.composer.models import PlatformPost
from apps.planning.agenda import build_agenda, day_rows
from apps.studio.tests.helpers import make_account, make_post, make_studio

BELIZE = ZoneInfo("America/Belize")
TODAY = date(2026, 12, 9)


@pytest.fixture
def studio(db):
    people = make_studio()
    people["ig"] = make_account(people["restaurant"], "Casa IG")
    people["fb"] = make_account(people["restaurant"], "Casa FB", "facebook")
    people["luma"] = make_account(people["skincare"], "Luma")
    return people


def _shown(post):
    """The platform posts as the calendar loads them."""
    posts = post.platform_posts.select_related("post", "social_account")
    return posts.annotate(effective_at=F("scheduled_at")).order_by("created_at")


def _day(number, posts=(), **extra):
    return {"date": date(2026, 12, number), "posts": list(posts), **extra}


def test_a_post_on_two_platforms_is_one_row_in_local_time(studio):
    at = datetime(2026, 12, 9, 2, 30, tzinfo=UTC)
    post = make_post(studio["restaurant"], studio["ig"], status="scheduled", when=at)
    PlatformPost.objects.create(post=post, social_account=studio["fb"], status="failed", scheduled_at=at)
    [row] = day_rows(_shown(post), BELIZE)
    assert row["platforms"] == ["Instagram", "Facebook"] and row["statuses"] == ["scheduled", "failed"]
    assert row["time"] == "20:30"  # 02:30 UTC is the evening before in Belize


def test_opens_on_today_or_the_first_day_with_a_post(studio):
    at = datetime(2026, 12, 11, 15, tzinfo=UTC)
    post = make_post(studio["restaurant"], studio["ig"], status="scheduled", when=at)
    posts = _shown(post)
    assert build_agenda([_day(8), _day(9), _day(11, posts)], TODAY, BELIZE)["start"] == TODAY
    # Another month: neighbouring days shown only to fill the week never open it.
    other = build_agenda([_day(1, posts, outside=True), _day(3), _day(11, posts)], date(2027, 2, 1), BELIZE)
    assert other["start"] == date(2026, 12, 11)
    assert build_agenda([_day(3), _day(4)], date(2027, 2, 1), BELIZE)["start"] == date(2026, 12, 3)


@pytest.mark.parametrize("view", ["month", "week", "day"])
def test_the_phone_list_shows_only_this_clients_posts(client, studio, view):
    at = timezone.now() + timedelta(minutes=5)
    make_post(studio["restaurant"], studio["ig"], status="scheduled", when=at, title="Hudut Sunday")
    make_post(studio["skincare"], studio["luma"], status="scheduled", when=at, title="Luma launch")
    client.force_login(studio["owner"])
    local = timezone.localtime(at, BELIZE).date().isoformat()
    url = reverse("calendar:calendar", kwargs={"workspace_id": studio["restaurant"].id})
    page = client.get(url, {"mode": "calendar", "view": view, "date": local})
    body = page.content.decode()
    assert page.status_code == 200 and 'class="agenda' in body
    assert "Hudut Sunday" in body and "Luma launch" not in body
