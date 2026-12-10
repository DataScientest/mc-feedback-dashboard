"""Tests de l'API JSON /api/v1 : authentification, CSRF, format, import, agrégations."""

import io
import json
import re

import pandas as pd
import pytest

from app import api, routes
from tests.conftest import MC_A, RAW_COLUMNS, build_processed, csrf_headers

PUBLIC = {"/api/v1/csrf", "/api/v1/session", "/api/v1/login"}
UNSAFE = {"POST", "PUT", "PATCH", "DELETE"}


def _api_rules(app):
    """(méthode, URL concrète) pour chaque route de l'API."""
    out = []
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith("/api/v1"):
            continue
        url = re.sub(r"<(?:[^:>]+:)?([^>]+)>", lambda m: "data" if m.group(1) == "target" else "x", rule.rule)
        for method in sorted(rule.methods - {"HEAD", "OPTIONS"}):
            out.append((method, url))
    return out


def _strict_json(response):
    """Le JSON doit être standard : pas de NaN ni d'Infinity."""
    def reject(constant):
        raise ValueError(f"constante JSON non standard : {constant}")
    return json.loads(response.get_data(as_text=True), parse_constant=reject)


# --- Authentification -----------------------------------------------------------

def test_every_private_route_requires_auth(client):
    rules = _api_rules(client.application)
    assert len(rules) >= 20
    for method, url in rules:
        if url in PUBLIC:
            continue
        resp = client.open(url, method=method)
        assert resp.status_code == 401, (method, url, resp.status_code)
        assert _strict_json(resp) == {"error": {"code": "auth_required", "message": "Connexion requise."}}


def test_public_routes_answer_without_auth(client):
    assert client.get("/api/v1/csrf").status_code == 200
    # Anonyme : seulement l'état de connexion et le thème (visuel), aucune donnée
    anonymous = _strict_json(client.get("/api/v1/session"))["data"]
    assert set(anonymous) == {"authenticated", "seasonal_theme"}
    assert anonymous["authenticated"] is False


def test_session_reports_app_state(client, logged_in, write_data):
    write_data()
    data = _strict_json(client.get("/api/v1/session"))["data"]
    assert data["authenticated"] is True
    assert data["lang"] == "ALL"
    assert data["has_data"] is True and data["has_techaway"] is True
    assert data["last_update"]
    assert data["slack_channel"] == "#qualite-test"


def test_session_hides_update_date_without_data(client, logged_in, workdir):
    (workdir / "data" / "last_upload.txt").write_text("2026-12-08T12:00:00+00:00", encoding="utf-8")
    data = _strict_json(client.get("/api/v1/session"))["data"]
    assert data["has_data"] is False
    assert data["last_update"] is None


def test_login_validates_and_saves_credentials(client, monkeypatch):
    headers = csrf_headers(client)
    resp = client.post("/api/v1/login", json={"email": "", "password": ""}, headers=headers)
    assert resp.status_code == 400 and _strict_json(resp)["error"]["code"] == "missing_fields"

    monkeypatch.setattr(api, "get_auth", lambda e, p: None)
    resp = client.post("/api/v1/login", json={"email": "a@example.org", "password": "bad"}, headers=headers)
    assert resp.status_code == 401 and _strict_json(resp)["error"]["code"] == "invalid_credentials"

    monkeypatch.setattr(api, "get_auth", lambda e, p: "token")
    resp = client.post("/api/v1/login", json={"email": "a@example.org", "password": "good"}, headers=headers)
    assert resp.status_code == 200
    assert _strict_json(client.get("/api/v1/session"))["data"]["authenticated"] is True


def test_login_is_rate_limited(client, monkeypatch):
    monkeypatch.setattr(api, "get_auth", lambda e, p: None)
    headers = csrf_headers(client)
    codes = [
        client.post("/api/v1/login", json={"email": "a@example.org", "password": "x"}, headers=headers).status_code
        for _ in range(6)
    ]
    assert codes[:5] == [401] * 5
    assert codes[5] == 429


# --- CSRF -------------------------------------------------------------------------

def test_unsafe_routes_reject_missing_or_wrong_csrf(client, logged_in, write_data):
    write_data()
    client.get("/api/v1/csrf")  # jeton en session, mais pas renvoyé
    for method, url in _api_rules(client.application):
        if method not in UNSAFE:
            continue
        for headers in ({}, {"X-CSRF-Token": "faux"}):
            resp = client.open(url, method=method, json={}, headers=headers)
            assert resp.status_code == 403, (method, url, headers)
            assert _strict_json(resp)["error"]["code"] == "csrf"


def test_csrf_cookie_matches_session_token(client):
    resp = client.get("/api/v1/csrf")
    token = resp.get_json()["data"]["csrf_token"]
    cookie = client.get_cookie("csrf_token")
    assert cookie is not None and cookie.value == token
    assert "SameSite=Strict" in resp.headers["Set-Cookie"]


# --- Format JSON ---------------------------------------------------------------------

READ_ROUTES = [
    "/api/v1/dashboard",
    "/api/v1/trends/weekly",
    "/api/v1/grades/distribution",
    "/api/v1/animateurs",
    "/api/v1/animateurs/camille.roux@example.org",
    "/api/v1/animateurs/camille.roux@example.org/trend",
    "/api/v1/masterclasses",
    f"/api/v1/masterclasses/{MC_A}",
    f"/api/v1/masterclasses/{MC_A}/trend",
    "/api/v1/leaderboard",
    "/api/v1/techaway",
    "/api/v1/comments",
    "/api/v1/refresh/data",
    "/api/v1/slack/preview?action=bad",
]


@pytest.mark.parametrize("url", READ_ROUTES)
def test_read_routes_return_data_envelope(client, logged_in, write_data, url):
    write_data()
    resp = client.get(url)
    assert resp.status_code == 200, resp.get_data(as_text=True)
    assert resp.mimetype == "application/json"
    body = _strict_json(resp)
    assert set(body) == {"data"}
    assert resp.headers["Cache-Control"] == "no-store"


@pytest.mark.parametrize("url", [u for u in READ_ROUTES if "refresh" not in u])
def test_read_routes_without_data_say_so(client, logged_in, url):
    resp = client.get(url)
    assert resp.status_code == 409
    error = _strict_json(resp)["error"]
    assert error["code"] == "no_data" and error["message"]


def test_unknown_api_route_is_json_404(client, logged_in):
    resp = client.get("/api/v1/nope")
    assert resp.status_code == 404
    assert _strict_json(resp)["error"]["code"] == "not_found"


def test_unknown_animateur_is_404(client, logged_in, write_data):
    write_data()
    resp = client.get("/api/v1/animateurs/personne@example.org")
    assert resp.status_code == 404 and _strict_json(resp)["error"]["code"] == "not_found"


def test_epoch_dates_are_returned_as_null(client, logged_in, write_data):
    write_data()
    comments = _strict_json(client.get("/api/v1/comments?days=3650&grades=2"))["data"]["comments"]
    epoch = [c for c in comments if c["user_id"] == "u-epoch"]
    assert epoch == []  # hors fenêtre : la date factice n'est pas « récente »
    detail = _strict_json(client.get("/api/v1/animateurs/camille.roux@example.org"))["data"]
    dates = [s["date"] for s in detail["recent_sessions"]]
    assert None not in dates[1:] and all(d is None or not d.startswith("1970") for d in dates)


def test_animator_sessions_carry_their_individual_grades(client, logged_in, write_data):
    write_data()
    detail = _strict_json(client.get("/api/v1/animateurs/camille.roux@example.org?days=3650"))["data"]
    # Fixture : chaque session de camille reçoit les notes 5, 5, 5, 4
    regular = [s for s in detail["sessions"] if s["meeting_id"].startswith("m-") and s["meeting_id"] != "m-epoch"]
    assert regular and all(sorted(s["notes"]) == [4, 5, 5, 5] and s["grades"] == 4 for s in regular)


# --- Agrégations ------------------------------------------------------------------------

def test_weekly_trend_shape(client, logged_in, write_data):
    write_data()
    weeks = _strict_json(client.get("/api/v1/trends/weekly?weeks=12"))["data"]["weeks"]
    assert len(weeks) == 13
    assert [w["complete"] for w in weeks] == [True] * 12 + [False]
    full = weeks[:-1]
    assert all(w["sessions"] == 3 and w["grades"] == 12 for w in full)
    # moyenne d'animation de la semaine type : (19 + 16 + 12) / 12
    assert all(w["average"] == round(47 / 12, 2) and w["low_grades"] == 4 for w in full)


def test_grade_distribution_counts(client, logged_in, write_data):
    write_data()
    data = _strict_json(client.get("/api/v1/grades/distribution?days=3650"))["data"]
    assert [c["grade"] for c in data["counts"]] == [1, 2, 3, 4, 5]
    assert sum(c["count"] for c in data["counts"]) == data["total"]


def test_language_filter_changes_results(client, logged_in, write_data):
    write_data()
    total_all = _strict_json(client.get("/api/v1/grades/distribution?days=3650"))["data"]["total"]
    resp = client.put("/api/v1/session/language", json={"lang": "EN"}, headers=csrf_headers(client))
    assert resp.status_code == 200
    total_en = _strict_json(client.get("/api/v1/grades/distribution?days=3650"))["data"]["total"]
    assert 0 < total_en < total_all
    bad = client.put("/api/v1/session/language", json={"lang": "DE"}, headers=csrf_headers(client))
    assert bad.status_code == 400


def test_animateurs_list_has_recent_sessions(client, logged_in, write_data):
    write_data()
    roles = _strict_json(client.get("/api/v1/animateurs"))["data"]["roles"]
    by_email = {a["email"]: a for r in roles for a in r["animateurs"]}
    camille = by_email["camille.roux@example.org"]
    assert camille["active"] is True
    assert len(camille["recent_sessions"]) == 10
    dates = [s["date"] for s in camille["recent_sessions"]]
    assert dates == sorted(dates)


def test_leaderboard_defaults_match_jinja_page(client, logged_in, write_data):
    write_data()
    data = _strict_json(client.get("/api/v1/leaderboard?min_sessions=5"))["data"]
    assert data["selected_roles"] == ["Expert"]
    assert data["left"]["key"] == "anim" and data["right"]["key"] == "anim30"
    assert data["left"]["min_sessions"] == 5 and data["right"]["min_sessions"] == 1
    labels = [r["label"] for r in data["left"]["rows"]]
    assert "samuel.petit@example.org" not in labels  # rôle Externe exclu par défaut
    assert [r["rank"] for r in data["left"]["rows"]] == list(range(1, len(labels) + 1))


def test_techaway_grid_and_missing_export(client, logged_in, write_data):
    write_data()
    data = _strict_json(client.get("/api/v1/techaway"))["data"]
    assert data["available"] is True
    names = [v["name"] for v in data["verticals"]]
    assert names[0] == "TECHFORALL" and len(names) == 6
    da = next(v for v in data["verticals"] if v["name"] == "DATAANALYSIS")
    tps = da["levels"][0]["tps"]
    assert [t["average"] for t in tps] == [5.0, 4.0, 2.0, None]

    write_data(build_processed(techaway=False))
    assert _strict_json(client.get("/api/v1/techaway"))["data"] == {"available": False, "verticals": []}


# --- Import ---------------------------------------------------------------------------------

def _raw_csv(columns=RAW_COLUMNS):
    df = pd.DataFrame([{c: "1" for c in columns}])
    return io.BytesIO(df.to_csv(index=False).encode("utf-8"))


def test_upload_requires_a_file(client, logged_in):
    resp = client.post("/api/v1/upload", data={}, headers=csrf_headers(client), content_type="multipart/form-data")
    assert resp.status_code == 400 and _strict_json(resp)["error"]["code"] == "no_file"


def test_upload_rejects_bad_files_and_keeps_previous_source(client, logged_in, workdir):
    previous = workdir / "data" / "uploads" / "post_meeting_masterclass.csv"
    previous.write_text("ancienne source", encoding="utf-8")
    resp = client.post(
        "/api/v1/upload",
        data={
            "mc_file_fr": (_raw_csv(RAW_COLUMNS[:4]), "export.csv"),
            "mc_file_en": (io.BytesIO(b"x"), "export.xlsx"),
        },
        headers=csrf_headers(client),
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    error = _strict_json(resp)["error"]
    assert error["code"] == "invalid_files"
    reasons = {r["field"]: r["reason"] for r in error["rejected"]}
    assert "colonnes manquantes" in reasons["mc_file_fr"]
    assert ".csv" in reasons["mc_file_en"]
    assert previous.read_text(encoding="utf-8") == "ancienne source"
    assert not list((workdir / "data" / "uploads").glob("*.part"))


def test_upload_saves_valid_export_and_rebuilds(client, logged_in, workdir, monkeypatch):
    calls = []
    monkeypatch.setattr(api, "rebuild_processed_file", lambda: calls.append(1) or build_processed())
    resp = client.post(
        "/api/v1/upload",
        data={"ta_file_en": (_raw_csv(), "techaway_en.csv")},
        headers=csrf_headers(client),
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200, resp.get_data(as_text=True)
    assert _strict_json(resp)["data"]["saved"] == [{"field": "ta_file_en", "file": "techaway_en.csv"}]
    assert (workdir / "data" / "uploads" / "techaway_post_tp_en.csv").exists()
    assert calls == [1]


def test_upload_reports_empty_processing(client, logged_in, monkeypatch):
    monkeypatch.setattr(api, "rebuild_processed_file", lambda: None)
    resp = client.post(
        "/api/v1/upload",
        data={"mc_file_fr": (_raw_csv(), "mc.csv")},
        headers=csrf_headers(client),
        content_type="multipart/form-data",
    )
    assert resp.status_code == 422 and _strict_json(resp)["error"]["code"] == "empty_result"


# --- Slack -------------------------------------------------------------------------------------

def test_slack_preview_shows_channel_without_sending(client, logged_in, write_data, monkeypatch):
    write_data()
    sent = []
    monkeypatch.setitem(routes.SLACK_SENDERS, "wos", (lambda df: sent.append(1), "ok"))
    data = _strict_json(client.get("/api/v1/slack/preview?action=wos"))["data"]
    assert data["channel"] == "#qualite-test" and data["label"]
    assert isinstance(data["items"], list)
    assert sent == []
    assert client.get("/api/v1/slack/preview?action=zzz").status_code == 400


def test_slack_send_uses_shared_lock(client, logged_in, write_data, monkeypatch, workdir):
    write_data()
    sent = []
    monkeypatch.setitem(routes.SLACK_SENDERS, "bad", (lambda df: sent.append(len(df)), "ok"))
    headers = csrf_headers(client)
    resp = client.post("/api/v1/slack/send", json={"action": "bad"}, headers=headers)
    assert resp.status_code == 200 and _strict_json(resp)["data"]["sent"] is True
    assert len(sent) == 1

    (workdir / "data" / "slack_bad.lock").write_text("1 9999999999", encoding="utf-8")
    resp = client.post("/api/v1/slack/send", json={"action": "bad"}, headers=headers)
    assert resp.status_code == 409 and _strict_json(resp)["error"]["code"] == "busy"
    assert len(sent) == 1


def test_slack_ping_posts_test_message(client, logged_in, monkeypatch):
    from app import slack_handler
    posted = []
    monkeypatch.setattr(slack_handler, "post_message", lambda text, channel, **kw: posted.append((text, channel)))
    resp = client.post("/api/v1/slack/ping", json={}, headers=csrf_headers(client))
    assert resp.status_code == 200 and _strict_json(resp)["data"]["sent"] is True
    assert posted == [("test", "#qualite-test")]


# --- Actualisation ---------------------------------------------------------------------------------

def test_refresh_does_not_start_twice(client, logged_in, workdir):
    routes._write_refresh_state("running", "en cours", routes._REFRESH_STATE_FILE)
    resp = client.post("/api/v1/refresh/data", json={}, headers=csrf_headers(client))
    assert resp.status_code == 200
    assert _strict_json(resp)["data"]["status"] == "running"
    assert client.post("/api/v1/refresh/nope", json={}, headers=csrf_headers(client)).status_code == 404
