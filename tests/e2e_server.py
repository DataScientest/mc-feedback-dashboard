"""
Serveur des tests de bout en bout (frontend/e2e, Playwright).

Application réelle avec données fictives dans un dossier temporaire :
- Nexus simulé : seul le mot de passe E2E_PASSWORD est accepté ;
- aucun envoi Slack (les fonctions d'envoi sont remplacées) ;
- pas de scheduler, pas d'accès aux vraies données du dépôt.

Usage : python tests/e2e_server.py <port>
"""

import atexit
import os
import shutil
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
E2E_PASSWORD = "mot-de-passe-e2e"

workdir = Path(tempfile.mkdtemp(prefix="e2e-"))
atexit.register(shutil.rmtree, workdir, ignore_errors=True)
(workdir / "data" / "processed").mkdir(parents=True)
(workdir / "data" / "uploads").mkdir(parents=True)
os.chdir(workdir)
sys.path.insert(0, str(REPO))
os.environ.setdefault("SPA_BUILD_DIR", str(REPO / "frontend" / "build"))
os.environ["SEASONAL_THEME"] = ""

import pandas as pd  # noqa: E402

from tests.conftest import _row, build_processed  # noqa: E402  (fixe aussi les variables d'env de test)

os.environ["SLACK_TOKEN"] = ""

import app as app_package  # noqa: E402
from app import api, routes  # noqa: E402


def e2e_data():
    """Données de test, plus des avis négatifs récents pour le tableau de bord."""
    df = build_processed()
    recent = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0) - timedelta(days=2)
    extra = [
        _row(recent, "lea.martin@example.org", "Analyse des tendances", "m-recent", f"r{i}", g,
             comment="Les exemples allaient trop vite, difficile de suivre la démonstration")
        for i, g in enumerate([2, 3, 5])
    ]
    return pd.concat([df, pd.DataFrame(extra)], ignore_index=True)


e2e_data().to_csv(workdir / "data" / "processed" / "merged_processed.csv", index=False)
(workdir / "data" / "last_upload.txt").write_text(datetime.now().astimezone().isoformat(), encoding="utf-8")

app_package._start_scheduler = lambda app: None
api.get_auth = lambda email, password: "jeton" if password == E2E_PASSWORD else None
api.rebuild_processed_file = lambda: e2e_data()
routes.SLACK_SENDERS = {
    action: (lambda df: None, message) for action, (_send, message) in routes.SLACK_SENDERS.items()
}

flask_app = app_package.create_app()

if __name__ == "__main__":
    flask_app.run(port=int(sys.argv[1]), debug=False, use_reloader=False, threaded=True)
