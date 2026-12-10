"""Langue de l'interface côté serveur : cookie ui_lang (français par défaut)."""

import json

from tests.conftest import csrf_headers


def test_tr_outside_request_is_french():
    from backend.i18n import tr, ui_locale
    assert ui_locale() == "fr"
    assert tr("Bonjour", "Hello") == "Bonjour"


def test_api_error_french_by_default(client, logged_in):
    resp = client.put("/api/v1/session/language", json={"lang": "XX"}, headers=csrf_headers(client))
    assert resp.status_code == 400
    assert resp.get_json()["error"]["message"] == "Langue attendue : FR, EN ou ALL."


def test_api_error_english_with_cookie(client, logged_in):
    client.set_cookie("ui_lang", "en")
    resp = client.put("/api/v1/session/language", json={"lang": "XX"}, headers=csrf_headers(client))
    assert resp.status_code == 400
    error = resp.get_json()["error"]
    assert error == {"code": "invalid_lang", "message": "Expected language: FR, EN or ALL."}


def test_auth_required_and_no_data_translated(client, logged_in):
    # Pas de données importées : NoDataError remonté par api_view
    assert "Aucun fichier" in client.get("/api/v1/dashboard").get_json()["error"]["message"]
    client.set_cookie("ui_lang", "en")
    assert client.get("/api/v1/dashboard").get_json()["error"]["message"] == "No data file has been imported yet."


def test_auth_required_english(client):
    client.set_cookie("ui_lang", "en")
    resp = client.get("/api/v1/dashboard")
    assert resp.status_code == 401
    assert resp.get_json()["error"] == {"code": "auth_required", "message": "Sign-in required."}


def test_unknown_cookie_value_falls_back_to_french(client):
    client.set_cookie("ui_lang", "de")
    assert client.get("/api/v1/dashboard").get_json()["error"]["message"] == "Connexion requise."


def test_refresh_state_stored_in_both_languages(client, logged_in, workdir):
    from app import routes
    routes._write_refresh_state("success", "Données mises à jour avec succès !",
                                routes._REFRESH_STATE_FILE, "Data updated successfully!")
    stored = json.loads((workdir / routes._REFRESH_STATE_FILE).read_text(encoding="utf-8"))
    assert stored["message_en"] == "Data updated successfully!"

    fr = client.get("/api/v1/refresh/data").get_json()["data"]
    assert fr == {"status": "success", "message": "Données mises à jour avec succès !"}
    client.set_cookie("ui_lang", "en")
    en = client.get("/api/v1/refresh/data").get_json()["data"]
    assert en == {"status": "success", "message": "Data updated successfully!"}


def test_refresh_state_legacy_file_without_english(client, logged_in, workdir):
    from app import routes
    (workdir / routes._REFRESH_STATE_FILE).write_text(
        json.dumps({"status": "error", "message": "Ancien message"}), encoding="utf-8")
    client.set_cookie("ui_lang", "en")
    assert client.get("/api/v1/refresh/data").get_json()["data"]["message"] == "Ancien message"


def test_not_found_page_english(client, logged_in):
    resp = client.get("/reeval/nope")
    assert resp.status_code == 404
    assert 'lang="fr"' in resp.get_data(as_text=True) and "Page introuvable" in resp.get_data(as_text=True)
    client.set_cookie("ui_lang", "en")
    html = client.get("/reeval/nope").get_data(as_text=True)
    assert 'lang="en"' in html and "Page not found" in html and "Go to the dashboard" in html


# --- Page /reeval --------------------------------------------------------------------------

def test_reeval_dashboard_french_by_default(client, logged_in):
    html = client.get("/reeval/dashboard").get_data(as_text=True)
    assert '<html lang="fr">' in html
    assert "Ajouter une source" in html and "Tableau de bord" in html
    assert '"confirmClear": "Vider toutes les donn' in html or "Vider toutes les donn" in html


def test_reeval_dashboard_english_with_cookie(client, logged_in):
    client.set_cookie("ui_lang", "en")
    html = client.get("/reeval/dashboard").get_data(as_text=True)
    assert '<html lang="en">' in html
    for text in ("Add a source", "Loaded cohorts", "Dashboard", "Hosts", "Leaderboard",
                 "Breakdown by module", "Clear all loaded data?"):
        assert text in html, text
    assert "Ajouter une source" not in html and "Tableau de bord" not in html


def test_reeval_api_messages_translated(client, logged_in):
    resp = client.post("/reeval/api/add-source", json={"type": "nope", "id": 1})
    assert resp.status_code == 400 and resp.get_json()["error"].startswith("Type invalide")
    client.set_cookie("ui_lang", "en")
    resp = client.post("/reeval/api/add-source", json={"type": "user", "id": "abc"})
    assert resp.get_json()["error"] == "ID must be a number."


def test_reeval_progress_translated_at_read_time(client, logged_in, monkeypatch):
    from reevaluation_time_exercise.app import routes as reeval_routes
    monkeypatch.setattr(reeval_routes, "_fetch_progress", {
        "running": False, "current": 3, "total": 3, "done": True, "error": None,
        "message": reeval_routes._msg("Terminé : 3 utilisateurs traités.", "Done - processed 3 users."),
    })
    assert client.get("/reeval/api/progress").get_json()["message"] == "Terminé : 3 utilisateurs traités."
    client.set_cookie("ui_lang", "en")
    data = client.get("/reeval/api/progress").get_json()
    assert data["message"] == "Done - processed 3 users." and data["current"] == 3
