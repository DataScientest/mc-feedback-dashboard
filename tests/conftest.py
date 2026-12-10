"""
Fixtures communes : application Flask isolée dans un dossier temporaire.

Le code de l'application lit et écrit des chemins relatifs (data/, logs/) :
chaque test tourne donc dans son propre dossier de travail, avec des données
fictives, sans jamais toucher aux vraies données du dépôt.
"""

import os
from datetime import datetime, timedelta

import pandas as pd
import pytest
from cryptography.fernet import Fernet

# Avant tout import de l'application : clé de chiffrement de test, pas de
# thème saisonnier, aucun envoi Slack possible.
os.environ["CREDENTIALS_KEY"] = Fernet.generate_key().decode()
os.environ["SLACK_TOKEN"] = "xoxb-test"
os.environ["SLACK_CHANNEL"] = "#qualite-test"

import app as app_package  # noqa: E402
from app.extensions import limiter  # noqa: E402

MC_A = "Ansible"                      # masterclass officielle, pôle DevOps
MC_B = "Analyse des tendances"        # masterclass officielle, pôle DevOps
MC_OTHER = "Atelier hors catalogue"   # absente du mapping

ANIMATORS = {
    "camille.roux@example.org": "Expert",
    "lea.martin@example.org": "Expert",
    "samuel.petit@example.org": "Externe",
}


def _row(day, animator, masterclass, meeting, user, grade, content=None, comment="", lang="FR", verticale="Not TechAway"):
    return {
        "Language": lang,
        "Cohort ID": 1,
        "User ID": user,
        "User Fullname": f"Apprenant {user}",
        "Meeting Animator": animator,
        "Meeting Name": f"Session {meeting}",
        "Meeting ID": meeting,
        "Meeting Start Date": day.strftime("%Y-%m-%d %H:%M:%S"),
        "Animator Grade": grade,
        "Content Grade": grade if content is None else content,
        "Comment": comment,
        "Masterclass": masterclass,
        "Verticale": verticale,
        "Animator Role": ANIMATORS.get(animator, "Rôle inconnu"),
    }


def build_processed(techaway=True):
    """Export traité fictif : 3 animateurs, 3 masterclasses, avis récents et anciens."""
    now = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)
    monday = now - timedelta(days=now.weekday())
    rows = []
    user = 0
    # Semaines complètes uniquement (lundi, mardi, mercredi), la semaine en
    # cours ne reçoit que les avis TechAway.
    for weeks_ago in range(1, 21):
        for i, (animator, mc) in enumerate([
            ("camille.roux@example.org", MC_A),
            ("lea.martin@example.org", MC_B),
            ("samuel.petit@example.org", MC_OTHER),
        ]):
            day = monday - timedelta(weeks=weeks_ago) + timedelta(days=i)
            meeting = f"m-{weeks_ago}-{i}"
            grades = {0: [5, 5, 5, 4], 1: [4, 4, 3, 5], 2: [2, 3, 4, 3]}[i]
            for g in grades:
                user += 1
                comment = "Le rythme était trop rapide pour la partie pratique" if g <= 3 else "Très clair, merci pour les exemples"
                rows.append(_row(day, animator, mc, meeting, f"u{user}", g, comment=comment, lang="FR" if user % 3 else "EN"))
    # Date factice (1970-01-01) : doit être traitée comme absente
    rows.append(_row(datetime(1970, 1, 1), "camille.roux@example.org", MC_A, "m-epoch", "u-epoch", 2,
                     comment="Avis rattaché à une date factice de l'export"))
    if techaway:
        day = monday
        for tp, grade in [(1, 5), (2, 4), (3, 2)]:
            user += 1
            rows.append(_row(day, "lea.martin@example.org", f"DATAANALYSIS-N1 - TP {tp}", f"ta-{tp}",
                             f"u{user}", grade, comment="Exercice utile", verticale="DATAANALYSIS"))
    return pd.DataFrame(rows)


RAW_COLUMNS = (
    "Survey Answer Date", "Cohort ID", "User ID", "User Fullname", "Meeting Animator",
    "Meeting Name", "Meeting ID", "Meeting Start Date", "Question ID", "Answer",
)


@pytest.fixture
def workdir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data" / "processed").mkdir(parents=True)
    (tmp_path / "data" / "uploads").mkdir(parents=True)
    return tmp_path


@pytest.fixture
def write_data(workdir):
    def write(df=None):
        df = build_processed() if df is None else df
        df.to_csv(workdir / "data" / "processed" / "merged_processed.csv", index=False)
        (workdir / "data" / "last_upload.txt").write_text(datetime.now().astimezone().isoformat(), encoding="utf-8")
        return df
    return write


@pytest.fixture
def flask_app(workdir, monkeypatch):
    # Pas de scheduler (ni récap Slack de rattrapage) pendant les tests
    monkeypatch.setattr(app_package, "_start_scheduler", lambda app: None)
    application = app_package.create_app()
    application.config.update(TESTING=True)
    limiter.reset()
    from app import routes
    routes._processed_cache.update(signature=None, df=None)
    yield application
    limiter.reset()


@pytest.fixture
def client(flask_app):
    return flask_app.test_client()


@pytest.fixture
def logged_in(workdir):
    from backend.nexus_client import save_credentials
    save_credentials("ops@example.org", "secret")


def csrf_headers(client):
    token = client.get("/api/v1/csrf").get_json()["data"]["csrf_token"]
    return {"X-CSRF-Token": token}
