"""Service de l'application SvelteKit, anciennes adresses et pages vues."""

import json
import logging

import pytest

from app import spa

from .conftest import csrf_headers


@pytest.fixture
def build(tmp_path, monkeypatch):
    """Build minimal de l'application : la coquille et un fichier haché."""
    root = tmp_path / "build"
    (root / "_app" / "immutable").mkdir(parents=True)
    (root / "200.html").write_text("<!doctype html><title>app</title>", encoding="utf-8")
    (root / "_app" / "immutable" / "start.abc.js").write_text("export{}", encoding="utf-8")
    (root / "favicon.svg").write_text("<svg/>", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("hors du build", encoding="utf-8")
    monkeypatch.setattr(spa, "SPA_DIR", root)
    return root


@pytest.fixture
def visits():
    """Lignes écrites dans le journal des pages vues."""
    records = []

    class Collect(logging.Handler):
        def emit(self, record):
            records.append(json.loads(record.getMessage()))

    handler = Collect()
    logger = logging.getLogger("visits")
    logger.addHandler(handler)
    yield records
    logger.removeHandler(handler)


# --- Service de l'application -------------------------------------------------------

@pytest.mark.parametrize("path", ["/", "/classement", "/animateurs/jean%40example.org", "/inconnue"])
def test_app_routes_get_the_shell_without_login(client, build, path):
    resp = client.get(path)
    assert resp.status_code == 200
    assert resp.mimetype == "text/html"
    assert b"<title>app</title>" in resp.data
    assert resp.headers["Cache-Control"] == "no-cache"
    assert resp.headers["X-Content-Type-Options"] == "nosniff"


def test_hashed_assets_are_cached_for_a_year(client, build):
    resp = client.get("/_app/immutable/start.abc.js")
    assert resp.status_code == 200
    assert "immutable" in resp.headers["Cache-Control"]
    assert client.get("/favicon.svg").headers["Cache-Control"] == "no-cache"


def test_files_outside_the_build_are_never_served(client, build):
    for path in ("/../secret.txt", "/%2e%2e/secret.txt", "/_app/../../secret.txt"):
        assert b"hors du build" not in client.get(path).data


def test_unknown_api_path_stays_a_json_404(client, build, logged_in):
    resp = client.get("/api/v1/nexiste-pas")
    assert resp.status_code == 404
    assert resp.get_json()["error"]["code"] == "not_found"


def test_missing_build_is_a_503(client, tmp_path, monkeypatch):
    monkeypatch.setattr(spa, "SPA_DIR", tmp_path / "absent")
    resp = client.get("/")
    assert resp.status_code == 503
    assert "Interface indisponible" in resp.get_data(as_text=True)


# --- Anciennes adresses -------------------------------------------------------------------

@pytest.mark.parametrize("old, new", [
    ("/dashboard", "/"),
    ("/leaderboard", "/classement"),
    ("/slack_bot", "/slack"),
    ("/upload", "/importer"),
    ("/login", "/connexion"),
    ("/animateur/jean@example.org", "/animateurs/jean%40example.org"),
    ("/masterclass/Analyse des tendances", "/masterclasses/Analyse%20des%20tendances"),
    ("/v2/classement?gauche=mc", "/classement?gauche=mc"),
    ("/v2", "/"),
    # Les filtres des anciens favoris sont traduits, les inconnus abandonnés
    ("/leaderboard?left=mc&right=mc30&min_sessions=5&active_set=1&active_only=0&role=Expert&role=Cyber&x=1",
     "/classement?gauche=mc&droite=mc30&min=5&roles=Expert&roles=Cyber&actifs=0"),
    ("/leaderboard?roles_set=1", "/classement?roles="),
    ("/animateur/jean@example.org?days=90&negative_only=1", "/animateurs/jean%40example.org?jours=90&negatifs=1"),
    ("/dashboard?days=7", "/"),
])
def test_old_addresses_redirect_without_login(client, old, new):
    resp = client.get(old)
    assert resp.status_code == 302
    assert resp.headers["Location"] == new


def test_server_pages_send_anonymous_users_to_the_login_screen(client):
    resp = client.get("/reeval/")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/connexion?suite=/reeval/"


# --- Pages vues ---------------------------------------------------------------------------

def test_navigation_is_logged_under_the_historic_endpoint(client, logged_in, visits):
    resp = client.post(
        "/api/v1/visit",
        json={"route": "/animateurs/[email]", "params": {"email": "jean@example.org"}, "path": "/animateurs/jean%40example.org"},
        headers=csrf_headers(client),
    )
    assert resp.status_code == 204
    assert len(visits) == 1
    assert visits[0]["endpoint"] == "main.animateur_detail"
    assert visits[0]["args"] == {"animateur": "jean@example.org"}


def test_unknown_routes_are_not_logged(client, logged_in, visits):
    headers = csrf_headers(client)
    for body in ({"route": "/connexion"}, {"route": "/animateurs/[email]", "params": {}}, {}):
        assert client.post("/api/v1/visit", json=body, headers=headers).status_code == 204
    assert visits == []


def test_the_app_shell_itself_is_not_counted(client, build, visits):
    client.get("/classement")
    assert visits == []


def test_missing_app_chunk_is_a_404_not_the_html_shell(client, build):
    resp = client.get("/_app/immutable/nodes/5.OLDHASH.js")
    assert resp.status_code == 404
