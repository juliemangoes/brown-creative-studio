"""The bar along the bottom on phones, in the studio and the portal; the source link moves into the menu."""

import re

import pytest
from django.urls import reverse

from apps.studio.tests.helpers import make_studio

SOURCE = "data-source-code-link"


@pytest.fixture
def studio(db):
    return make_studio()


def _get(client, user, url):
    client.force_login(user)
    response = client.get(url)
    assert response.status_code == 200
    return response.content.decode()


def _bar(html):
    return re.search(r'<nav class="bottom-bar.*?</nav>', html, re.S).group(0)


def _links(html):
    return re.findall(r'<a href="([^"]+)"', _bar(html))


@pytest.mark.django_db
def test_studio_bar_has_everyday_sections_and_menu(studio, client):
    html = _get(client, studio["owner"], reverse("studio:today"))
    bar = _bar(html)
    assert len(_links(html)) == 4 and 'aria-controls="studio-drawer"' in bar
    assert bar.count('aria-current="page"') == 1 and "data-here" not in bar


@pytest.mark.django_db
def test_menu_is_marked_when_the_page_is_not_in_the_bar(studio, client):
    ws = studio["restaurant"]
    html = _get(client, studio["owner"], reverse("research:index", args=[ws.id]))
    assert "data-here" in _bar(html) and "aria-current" not in _bar(html)


@pytest.mark.django_db
def test_studio_menu_links_to_the_source(studio, client):
    html = _get(client, studio["owner"], reverse("studio:today"))
    drawer = html[html.index('id="studio-drawer"') : html.index("</aside>", html.index('id="studio-drawer"'))]
    assert SOURCE in drawer


@pytest.mark.django_db
def test_the_composer_is_full_screen(studio, client):
    ws = studio["restaurant"]
    html = _get(client, studio["owner"], reverse("composer:compose", args=[ws.id]))
    assert 'class="bottom-bar' not in html


@pytest.mark.django_db
def test_portal_bar_and_menu(studio, client):
    ws = studio["restaurant"]
    client.force_login(studio["restaurant_client"])
    session = client.session
    session["is_portal_session"] = True
    session["portal_workspace_id"] = str(ws.id)
    session.save()
    html = client.get(reverse("client_portal:dashboard")).content.decode()
    bar = _bar(html)
    links = _links(html)
    assert links[:2] == [reverse("client_portal:dashboard"), reverse("client_portal:approval_queue")]
    assert all(link.startswith("/portal/") for link in links) and len(links) <= 4
    assert bar.count('aria-current="page"') == 1
    menu = html[html.index('id="portal-menu"') : html.index("</nav>", html.index('id="portal-menu"'))]
    assert SOURCE in menu and reverse("about:terms") in menu and reverse("about:privacy") in menu
