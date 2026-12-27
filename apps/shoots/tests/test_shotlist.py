"""The shot list: types, starter sets, what is missing, the day's time, order, scripts, clip numbers, scope."""

import json
from datetime import time, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.planning.services import quick_plan
from apps.shoots import services, shotlist
from apps.shoots.models import Shoot, Shot
from apps.studio.tests.helpers import join, make_studio, make_user

LINE = "The comal is already hot."


@pytest.fixture
def studio(db):
    people = make_studio()
    people["freelancer"] = make_user("cam@freelance.test", people["org"], name="Cam")
    join(people["freelancer"], people["restaurant"], "contributor")
    people["shoot"] = _shoot(people["restaurant"], locations=["Kitchen", "Patio"], equipment=["Sony FX3"])
    people["shoot"].crew.add(people["freelancer"])
    return people


def _shoot(ws, title="Menu shoot", **kw):
    day = timezone.localdate() + timedelta(days=5)
    return Shoot.objects.create(workspace=ws, title=title, date=day, call_time=time(9), wrap_time=time(10), **kw)


def _reel(studio, **kw):
    day = timezone.localdate() + timedelta(days=10)
    plan = quick_plan(studio["restaurant"], studio["editor"], title="Kitchen at dawn", target_date=day, format="reel")
    for name, value in kw.items():
        setattr(plan, name, value)
    plan.save()
    return plan.post


def _url(name, shoot, **kw):
    return reverse(f"shoots:{name}", kwargs={"workspace_id": shoot.workspace_id, "shoot_id": shoot.id, **kw})


# ── Planning ─────────────────────────────────────────────────────────────────


def test_a_starter_set_fills_in_what_a_reel_needs(client, studio):
    shoot, post = studio["shoot"], _reel(studio, hook="Rosa lights the comal", script=LINE)
    client.force_login(studio["editor"])
    client.post(_url("shots_from_posts", shoot), {"post_ids": [post.id], f"starter_{post.id}": "talking"})
    shots = list(shoot.shots.all())
    assert [s.kind for s in shots] == ["a_roll", "b_roll", "b_roll", "b_roll", "photo"]
    assert (shots[0].description, shots[0].script) == ("Rosa lights the comal", LINE)
    assert {s.post_id for s in shots} == {post.id} and {s.orientation for s in shots} == {"vertical"}
    assert not any(s.script for s in shots[1:])


def test_every_starter_set_makes_valid_shots(studio):
    for key, _ in shotlist.starter_choices():
        for fields in shotlist.starter_shots(key, hook="Hook", script=LINE, format="reel"):
            services.add_shot(studio["shoot"], **fields).full_clean()


def test_a_post_with_lines_and_nothing_to_cut_to_says_so(studio):
    shoot, post = studio["shoot"], _reel(studio)
    services.add_shot(shoot, description="Hello", post=post, kind="a_roll")
    assert shotlist.by_post(list(shoot.shots.all()))[0]["gaps"] == ["No b-roll to cut to"]
    services.add_shot(shoot, description="Flame", post=post, kind="b_roll")
    services.add_shot(shoot, description="Loose")
    groups = shotlist.by_post(list(shoot.shots.all()))
    assert groups[0]["gaps"] == [] and groups[-1]["post"] is None


def test_the_day_adds_up_and_readiness_warns(studio):
    shoot = studio["shoot"]  # one hour booked
    for n in range(5):
        services.add_shot(shoot, description=f"Line {n}", kind="a_roll")
    services.add_shot(shoot, description="Voice-over", kind="voice", later=True, minutes=45)
    plan = shotlist.time_plan(shoot, list(shoot.shots.all()))
    assert plan == {"needed": 75, "booked": 60, "over": 15}  # recorded later: not on the day
    missing = services.readiness(shoot)
    assert "Shot list runs 15 min over" in missing and "1 voice-over not written" in missing


def test_filming_order_goes_place_by_place(studio):
    shoot = studio["shoot"]
    for text, place, kind, priority in (
        ("Patio wide", "Patio", "b_roll", "must"),
        ("Pan", "Kitchen", "b_roll", "must"),
        ("Extra", "Kitchen", "a_roll", "nice"),
        ("Rosa speaks", "Kitchen", "a_roll", "must"),
    ):
        services.add_shot(shoot, description=text, location=place, kind=kind, priority=priority)
    services.add_shot(shoot, description="Closing words", kind="voice", later=True)
    services.tidy(shoot)
    groups = shotlist.by_place(list(shoot.shots.all()), shoot)
    assert [(g["place"], [s.description for s in g["shots"]]) for g in groups] == [
        ("Kitchen", ["Rosa speaks", "Pan", "Extra"]),
        ("Patio", ["Patio wide"]),
        ("", ["Closing words"]),
    ]


def test_moving_a_shot_to_another_place_saves_the_order_and_the_place(client, studio):
    shoot = studio["shoot"]
    one, two = (services.add_shot(shoot, description=d, location="Kitchen") for d in ("One", "Two"))
    elsewhere = services.add_shot(_shoot(studio["skincare"]), description="Another client's")
    client.force_login(studio["editor"])
    order = [{"id": str(two.id), "place": "Patio"}, {"id": str(elsewhere.id), "place": "Patio"}, {"id": str(one.id)}]
    response = client.post(_url("shots_order", shoot), json.dumps({"order": order}), content_type="application/json")
    assert response.json() == {"ordered": 2}
    assert [(s.description, s.location) for s in shoot.shots.all()] == [("Two", "Patio"), ("One", "Kitchen")]
    elsewhere.refresh_from_db()
    assert elsewhere.location == ""
    for bad in ("nonsense", json.dumps({"order": "x"}), json.dumps({"order": [1]}), json.dumps([])):
        assert client.post(_url("shots_order", shoot), bad, content_type="application/json").status_code == 400


def test_packing_lists_gear_and_props_with_the_shots_that_use_them(studio):
    shoot = studio["shoot"]
    services.add_shot(shoot, description="Pot", needs="copper pot, sony fx3")
    services.add_shot(shoot, description="Pour", needs="Copper pot")
    assert shotlist.packing(shoot, list(shoot.shots.all())) == [
        {"name": "Sony FX3", "codes": ["S01"]},
        {"name": "Copper pot", "codes": ["S01", "S02"]},
    ]


def test_several_lines_add_several_shots_and_audio_has_no_framing(client, studio):
    shoot = studio["shoot"]
    client.force_login(studio["editor"])
    client.post(
        _url("shot_add", shoot),
        {"shot-kind": "sound", "shot-description": "The comal\n\nThe street", "shot-framing": "wide"},
    )
    assert [(s.description, s.kind, s.framing, s.priority) for s in shoot.shots.all()] == [
        ("The comal", "sound", "", "must"),
        ("The street", "sound", "", "must"),
    ]


def test_editing_a_shot(client, studio):
    shoot, post = studio["shoot"], _reel(studio)
    shot = services.add_shot(shoot, description="Pot")
    client.force_login(studio["editor"])
    data = {"shot-kind": "a_roll", "shot-description": "Rosa speaks", "shot-script": LINE, "shot-post": post.id}
    response = client.post(_url("shot_edit", shoot, shot_id=shot.id), {**data, "status": "captured", "view": "order"})
    assert response["Location"].endswith("?view=order")
    shot.refresh_from_db()
    assert (shot.kind, shot.script, shot.post, shot.status) == ("a_roll", LINE, post, "captured")
    for view, text in (("", "Kitchen at dawn"), ("?view=order", "Tidy the order"), ("?view=script", LINE)):
        assert text in client.get(_url("detail", shoot) + view).content.decode()


# ── On set ───────────────────────────────────────────────────────────────────


def test_clip_numbers_noted_on_set_match_the_cameras_files(client, studio):
    shoot = studio["shoot"]
    shot = services.add_shot(shoot, description="Flame", kind="b_roll")
    ops = [
        {"op": "clip", "shot": str(shot.id), "text": "C0012, C0013"},
        {"op": "idea", "id": "7b1f3e0a-6a0e-4b39-9d7f-0c2f5d0c9a11", "text": "Cat on the wall", "kind": "photo"},
    ]
    client.force_login(studio["freelancer"])  # crew can do this without planning rights
    client.post(_url("sync", shoot), json.dumps({"ops": ops}), content_type="application/json")
    shots = list(shoot.shots.all())
    assert shots[0].clip == "C0012, C0013" and shots[1].kind == "photo"
    assert services.match_clip("C0013.MP4", shots) == shot
    assert services.match_clip("C00130.MP4", shots) is None and services.match_clip("other.mov", shots) is None
    assert services.match_clip("a12.mov", [Shot(clip="12")]) is None  # too short to be sure


def test_on_set_page_carries_everything_the_crew_needs(client, studio):
    services.add_shot(studio["shoot"], description="Rosa", kind="a_roll", script=LINE, who="Rosa", needs="Lapel mic")
    client.force_login(studio["freelancer"])
    data = client.get(_url("on_set", studio["shoot"])).context["data"]
    shot = data["shots"][0]
    assert (shot["script"], shot["who"], shot["needs"], shot["minutes"]) == (LINE, "Rosa", ["Lapel mic"], 15)
    assert data["wrap_time"] == "10:00" and [i["name"] for i in data["packing"]] == ["Sony FX3", "Lapel mic"]


# ── Who sees what ────────────────────────────────────────────────────────────


def test_lines_reach_the_call_sheet_only_when_the_studio_says_so(client, studio):
    shoot = studio["shoot"]
    services.add_shot(
        shoot, description="Rosa", kind="a_roll", script=LINE, notes="SECRET note", clip="C0099", needs="Hidden prop"
    )
    shoot.share_enabled = True
    shoot.save()
    url = reverse("shoots_public:call_sheet", kwargs={"token": shoot.share_token})
    body = client.get(url).content.decode()
    assert "A-roll" in body
    for private in (LINE, "SECRET note", "C0099", "Hidden prop"):
        assert private not in body
    shoot.share_script = True
    shoot.save()
    body = client.get(url).content.decode()
    assert LINE in body and "SECRET note" not in body
    assert client.get(reverse("shoots_public:call_sheet_pdf", kwargs={"token": shoot.share_token})).status_code == 200


def test_only_planners_change_the_list_and_never_across_clients(client, studio):
    shoot, luma = studio["shoot"], _shoot(studio["skincare"], "Luma flat-lays")
    shot, theirs = services.add_shot(shoot, description="Pot"), services.add_shot(luma, description="Serum")
    data = {"shot-kind": "photo", "shot-description": "Changed"}

    client.force_login(studio["freelancer"])  # crew, not a planner
    for url in (
        _url("shot_edit", shoot, shot_id=shot.id),
        _url("shots_order", shoot),
        _url("shot_add", shoot),
        _url("shots_from_posts", shoot),
    ):
        assert client.post(url, data).status_code == 403, url

    client.force_login(studio["editor"])  # plans Casa Maya, not Luma
    casa = studio["restaurant"].id
    ids = {"workspace_id": casa, "shoot_id": luma.id}
    assert client.post(reverse("shoots:shot_edit", kwargs={**ids, "shot_id": theirs.id}), data).status_code == 404
    assert client.post(reverse("shoots:shots_order", kwargs=ids), {"tidy": "1"}).status_code == 404
    assert client.post(_url("shot_edit", shoot, shot_id=theirs.id), data).status_code == 404
    for url in (_url("shot_edit", luma, shot_id=theirs.id), _url("shots_order", luma)):
        assert client.post(url, data).status_code in (302, 403, 404), url

    from apps.composer.models import Post

    foreign = Post.objects.create(workspace=studio["skincare"], title="Luma post")
    client.post(_url("shot_add", shoot), {**data, "shot-post": foreign.id})
    theirs.refresh_from_db()
    assert theirs.description == "Serum" and shoot.shots.count() == 1  # another client's post is not a choice

    client.force_login(studio["restaurant_client"])
    for url in (_url("shot_edit", shoot, shot_id=shot.id), _url("shots_order", shoot)):
        assert client.post(url, data).status_code in (302, 403, 404), url
    shot.refresh_from_db()
    assert shot.description == "Pot"
