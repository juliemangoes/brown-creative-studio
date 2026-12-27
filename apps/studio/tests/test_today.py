"""Today: real items, sorted and linked, and never another client's data."""

import re
from datetime import timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.clients.models import ClientProfile, Retainer, ServiceLine
from apps.clients.services import profile_for
from apps.organizations.models import Organization
from apps.studio.tests.helpers import join, make_account, make_post, make_studio, make_user
from apps.studio.today import Today, build_today, published_counts
from apps.workspaces.models import Workspace


@pytest.fixture
def studio(db):
    people = make_studio()
    now = timezone.now()
    r, s = people["restaurant"], people["skincare"]
    people["r_account"] = make_account(r, "Casa Maya")
    people["s_account"] = make_account(s, "Luma")
    make_post(r, people["r_account"], status="pending_client", when=now + timedelta(days=2), title="Brunch carousel")
    make_post(r, people["r_account"], status="pending_review", when=now - timedelta(hours=5), title="Late taco reel")
    make_post(s, people["s_account"], status="pending_client", when=now + timedelta(days=1), title="Serum launch")
    make_post(r, people["r_account"], status="scheduled", when=now + timedelta(days=3), title="Friday special")
    failed = make_post(s, people["s_account"], status="failed", when=now - timedelta(hours=1), title="Sunscreen tips")
    failed.platform_posts.update(publish_error="Instagram rejected the image: aspect ratio")
    make_account(s, "Luma Page", platform="facebook", status="disconnected")
    return people


def _titles(items):
    return [item.post.title for item in items]


def test_approvals_are_sorted_by_due_date_with_overdue_first(studio):
    today = build_today(studio["owner"], studio["org"])
    assert _titles(today.approvals) == ["Late taco reel", "Serum launch", "Brunch carousel"]
    late = today.approvals[0]
    assert late.overdue and late.waiting_on == "Internal review"
    assert today.approvals[1].due_soon and today.approvals[1].waiting_on == "Client"


def test_next_seven_days_failed_posts_and_accounts(studio):
    today = build_today(studio["owner"], studio["org"])
    upcoming = [item.post.title for items in today.upcoming.values() for item in items]
    assert "Friday special" in upcoming and "Sunscreen tips" not in upcoming
    assert _titles(today.failed) == ["Sunscreen tips"]
    assert "aspect ratio" in today.failed[0].error
    assert [row["account"].account_name for row in today.accounts] == ["Luma Page"]


def test_the_week_lists_seven_days_from_today_even_when_empty(studio):
    today = build_today(studio["owner"], studio["org"])
    days = [day for day, _ in today.week]
    assert len(days) == 7 and days == [days[0] + timedelta(days=n) for n in range(7)]
    assert sum(len(items) for _, items in today.week) == sum(len(items) for items in today.upcoming.values())
    assert any(not items for _, items in today.week)


def test_content_gaps_follow_the_retainer_and_skip_inactive_clients(studio):
    now = timezone.now()
    Retainer.objects.create(
        workspace=studio["restaurant"],
        name="Small",
        monthly_fee=Decimal("500"),
        starts_on=timezone.localdate(),
        posts_per_month=3,
    )
    for day in (5, 12):
        make_post(studio["restaurant"], studio["r_account"], status="approved", when=now + timedelta(days=day))
    ServiceLine.objects.create(workspace=studio["skincare"], kind="social_media", status="paused")
    gaps = {row["workspace"].name: row["signal"] for row in build_today(studio["owner"], studio["org"]).gaps}
    # Restaurant: 3 (pending + scheduled) + 2 approved planned ≥ 3 → no gap. Skincare: social media paused → skipped.
    assert gaps == {}

    profile = profile_for(studio["restaurant"])
    Retainer.objects.filter(workspace=studio["restaurant"]).update(posts_per_month=20)
    gaps = {row["workspace"].name: row["signal"] for row in build_today(studio["owner"], studio["org"]).gaps}
    assert gaps["Casa Maya Restaurant"].tone == "danger"
    assert profile.stage == "active"


def test_stalled_onboarding(studio):
    profile = profile_for(studio["skincare"])
    profile.stage = ClientProfile.Stage.ONBOARDING
    profile.stage_changed_at = timezone.now() - timedelta(days=20)
    profile.save()
    stalled = build_today(studio["owner"], studio["org"]).stalled
    assert [(row["workspace"].name, row["days"]) for row in stalled] == [("Luma Skincare", 20)]
    # Recent onboarding is not stalled.
    profile.stage_changed_at = timezone.now() - timedelta(days=3)
    profile.save()
    assert build_today(studio["owner"], studio["org"]).stalled == []


def test_one_client_view(studio):
    today = build_today(studio["owner"], studio["org"], selected=studio["skincare"])
    assert _titles(today.approvals) == ["Serum launch"]
    assert _titles(today.failed) == ["Sunscreen tips"]


def test_staff_only_see_clients_they_work_on(studio):
    today = build_today(studio["editor"], studio["org"])  # restaurant only
    assert {item.workspace.name for item in today.approvals} == {"Casa Maya Restaurant"}
    assert today.failed == [] and today.accounts == []


def test_selected_workspace_outside_the_users_scope_yields_nothing(studio):
    today = build_today(studio["editor"], studio["org"], selected=studio["skincare"])
    assert today.approvals == [] and today.failed == [] and today.accounts == []


def test_client_memberships_never_feed_today(studio):
    # A studio member who is also a client somewhere: their client workspace stays out.
    join(studio["editor"], studio["skincare"], "client")
    today = build_today(studio["editor"], studio["org"])
    assert {ws.name for ws in today.workspaces} == {"Casa Maya Restaurant"}


# ── Views ────────────────────────────────────────────────────────────────────


def test_today_page_renders_real_items_with_links(client, studio):
    client.force_login(studio["owner"])
    response = client.get(reverse("studio:today"))
    assert response.status_code == 200
    body = response.content.decode()
    for title in ("Late taco reel", "Serum launch", "Friday special", "Sunscreen tips", "Luma Page"):
        assert title in body
    assert reverse("social_accounts:list", kwargs={"workspace_id": studio["skincare"].id}) in body
    assert "?mode=list&amp;tab=approvals" in body


def test_dashboard_sends_staff_to_today(client, studio):
    client.force_login(studio["owner"])
    response = client.get(reverse("dashboard"))
    assert response.status_code == 302 and response["Location"] == reverse("studio:today")


def test_today_for_one_client(client, studio):
    client.force_login(studio["owner"])
    body = client.get(reverse("studio:today_client", kwargs={"workspace_id": studio["restaurant"].id})).content.decode()
    assert "Brunch carousel" in body and "Serum launch" not in body


def test_today_for_a_client_i_do_not_work_on_is_forbidden(client, studio):
    client.force_login(studio["editor"])
    url = reverse("studio:today_client", kwargs={"workspace_id": studio["skincare"].id})
    assert client.get(url).status_code == 403


def test_client_users_cannot_open_today(client, studio):
    client.force_login(studio["restaurant_client"])
    response = client.get(reverse("studio:today"))
    assert response.status_code == 302 and response["Location"] == reverse("client_portal:dashboard")
    url = reverse("studio:today_client", kwargs={"workspace_id": studio["restaurant"].id})
    assert client.get(url).status_code == 403
    url = reverse("studio:today_client", kwargs={"workspace_id": studio["skincare"].id})
    assert client.get(url).status_code == 403


def test_another_studio_sees_none_of_our_items(client, studio):
    other = Organization.objects.create(name="Another Studio")
    rival = make_user("rival@other.test", other, "owner")
    join(rival, Workspace.objects.create(organization=other, name="Their Client"), "owner")
    client.force_login(rival)
    body = client.get(reverse("studio:today")).content.decode()
    assert "Serum launch" not in body and "Casa Maya" not in body
    assert (
        client.get(reverse("studio:today_client", kwargs={"workspace_id": studio["restaurant"].id})).status_code == 403
    )


def test_today_empty_state_for_a_new_studio(client, db):
    org = Organization.objects.create(name="Fresh Studio")
    owner = make_user("fresh@studio.test", org, "owner")
    client.force_login(owner)
    response = client.get(reverse("studio:today"))
    assert response.status_code == 200
    assert "No clients yet" in response.content.decode()


def test_today_shows_times_in_the_studio_time_zone(client, studio):
    from datetime import UTC, datetime

    tomorrow = (timezone.now() + timedelta(days=1)).date()
    when = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 23, 15, tzinfo=UTC)  # 17:15 in Guatemala (UTC-6)
    make_post(studio["restaurant"], studio["r_account"], status="scheduled", when=when, title="Evening special")
    client.force_login(studio["owner"])
    body = client.get(reverse("studio:today")).content.decode()
    assert "Times are in America/Guatemala" in body
    assert "17:15" in body and "23:15" not in body


# ── Phase 3: overdue tasks, onboarding runs, brand sign-offs ────────────────


def test_today_lists_overdue_tasks_in_scope(studio):
    from apps.projects.services import create_from_template, ensure_builtin_templates

    templates = ensure_builtin_templates(studio["org"])
    start = timezone.localdate() - timedelta(days=20)
    project = create_from_template(
        studio["restaurant"], templates["shoot"], name="Old shoot", starts_on=start, owner=studio["manager"]
    )
    create_from_template(
        studio["skincare"], templates["shoot"], name="Luma shoot", starts_on=start, owner=studio["owner"]
    )
    overdue = build_today(studio["editor"], studio["org"]).overdue_tasks  # restaurant only
    assert overdue and {t.workspace_id for t in overdue} == {studio["restaurant"].id}
    task = project.tasks.first()
    task.assignee = studio["contributor"]
    task.save()
    mine = build_today(studio["contributor"], studio["org"]).overdue_tasks
    assert [t.pk for t in mine] == [task.pk]  # freelancers: only their own


def test_quiet_onboarding_run_is_stalled(studio):
    from apps.client_onboarding.services import start_run

    run, _ = start_run(studio["skincare"], studio["owner"], services=["social_media"], contacts=[])
    assert build_today(studio["owner"], studio["org"]).stalled == []
    run.started_at = timezone.now() - timedelta(days=7)
    run.save()
    row = build_today(studio["owner"], studio["org"]).stalled[0]
    assert row["workspace"] == studio["skincare"] and row["waiting_on"] == "client" and row["quiet_days"] == 7


def test_brand_signoffs_waiting_and_sent_back(studio):
    from apps.brand.models import BrandStage

    BrandStage.objects.create(
        workspace=studio["restaurant"], key="strategy", status="changes_requested", client_comment="Warmer"
    )
    signoffs = build_today(studio["owner"], studio["org"]).brand_signoffs
    assert [s.key for s in signoffs] == ["strategy"]
    assert build_today(studio["contributor"], studio["org"]).brand_signoffs == []  # no client record access


# ── The figures at the top of Today, and approvals across clients ───────────


def test_published_counts_posts_once_and_compares_two_weeks(studio):
    now = timezone.now()
    one = make_post(studio["restaurant"], studio["r_account"], status="published", title="Two platforms")
    second = make_account(studio["restaurant"], "Casa Maya Page", platform="facebook")
    one.platform_posts.create(social_account=second, status="published")
    one.platform_posts.update(published_at=now - timedelta(days=2))
    older = make_post(studio["skincare"], studio["s_account"], status="published", title="Last week")
    older.platform_posts.update(published_at=now - timedelta(days=9))
    assert published_counts([studio["restaurant"].id, studio["skincare"].id], now) == (1, 1)
    assert published_counts([studio["skincare"].id], now) == (0, 1)
    assert published_counts([], now) == (0, 0)


def test_problem_posts_are_one_row_per_post_with_each_message_once():
    class Issue:
        def __init__(self, message):
            self.message = message

    class Row:
        def __init__(self, post_id, platform):
            self.post_id = self.post = post_id
            self.due = None
            self.social_account = type("A", (), {"get_platform_display": lambda _s: platform})()

    today = Today(
        workspaces=[],
        selected=None,
        publish_problems=[
            (Row(1, "Instagram"), [Issue("Not approved yet"), Issue("Needs a photo")]),
            (Row(1, "TikTok"), [Issue("Not approved yet"), Issue("Needs a video")]),
            (Row(2, "Facebook"), [Issue("Not approved yet")]),
        ],
    )
    rows = today.problem_posts
    assert [r["platforms"] for r in rows] == [["Instagram", "TikTok"], ["Facebook"]]
    assert rows[0]["messages"] == ["Not approved yet", "Needs a photo", "Needs a video"]
    assert today.attention_count == 2


def test_approvals_page_lists_every_client_the_person_works_on(client, studio):
    client.force_login(studio["owner"])
    body = client.get(reverse("studio:approvals")).content.decode()
    for title in ("Late taco reel", "Serum launch", "Brunch carousel"):
        assert title in body
    assert "Friday special" not in body  # scheduled, not waiting


def test_approvals_page_never_shows_a_client_the_person_is_not_on(client, studio):
    client.force_login(studio["editor"])  # on the restaurant only
    body = client.get(reverse("studio:approvals")).content.decode()
    assert "Brunch carousel" in body
    assert "Serum launch" not in body and "Luma" not in body


def test_approvals_page_leaves_out_clients_where_the_person_is_a_client(client, studio):
    join(studio["editor"], studio["skincare"], "client")
    client.force_login(studio["editor"])
    assert "Serum launch" not in client.get(reverse("studio:approvals")).content.decode()


def test_client_users_cannot_open_the_approvals_page(client, studio):
    client.force_login(studio["restaurant_client"])
    response = client.get(reverse("studio:approvals"))
    assert response.status_code == 302 and response["Location"] == reverse("client_portal:dashboard")


def test_today_puts_what_needs_attention_before_the_week(client, studio):
    """On a phone the page is one column, so the order of the markup is the order people see."""
    ws = studio["restaurant"]
    account = make_account(ws)
    now = timezone.now()
    make_post(ws, account, title="Broken", status="failed", when=now - timedelta(hours=2))
    make_post(ws, account, title="Soon", status="scheduled", when=now + timedelta(hours=5))
    client.force_login(studio["owner"])
    html = client.get(reverse("studio:today")).content.decode()
    assert html.index('id="next-title"') < html.index('id="fix-title"') < html.index('id="upcoming-title"')
    assert re.search(r"Up next, in \d+\s+hours?<", html)
