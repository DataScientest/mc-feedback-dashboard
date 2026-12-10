"""
Service du frontend SvelteKit (build statique de `frontend/`).

Les fichiers ne contiennent aucune donnée : ils sont servis sans
authentification, et c'est l'API /api/v1 qui exige la connexion. Toute URL
de l'application sans fichier correspondant reçoit 200.html (mode SPA).
"""

import os
from pathlib import Path

from flask import Blueprint, abort, current_app, make_response, send_file

SPA_DIR = Path(os.getenv("SPA_BUILD_DIR", Path(__file__).resolve().parent.parent / "frontend" / "build"))

# Adresses réservées au serveur : jamais servies par l'application
_RESERVED = ("api/", "reeval", "static/")

bp = Blueprint("spa", __name__)

_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
}


def _with_headers(response, immutable=False):
    for key, value in _SECURITY_HEADERS.items():
        response.headers.setdefault(key, value)
    # Les fichiers de _app/immutable/ ont un nom haché : cache d'un an.
    # Le reste (200.html surtout) est revalidé à chaque visite.
    response.headers["Cache-Control"] = (
        "public, max-age=31536000, immutable" if immutable else "no-cache"
    )
    return response


@bp.route("/", defaults={"path": ""})
@bp.route("/<path:path>")
def serve(path):
    # Une adresse d'API ou de module inconnue reste une 404 du serveur
    if path.startswith(_RESERVED):
        abort(404)
    root = SPA_DIR.resolve()
    entry = root / "200.html"
    if not entry.is_file():
        current_app.logger.error("Frontend absent : %s introuvable (lancer `npm run build` dans frontend/)", entry)
        abort(503)

    if path:
        candidate = (root / path).resolve()
        # Refuse toute sortie du dossier de build (../)
        if root in candidate.parents and candidate.is_file():
            return _with_headers(send_file(candidate), immutable=path.startswith("_app/immutable/"))
        # Un module ou une feuille absent (ancien hash après un déploiement) : 404, pas la page HTML
        if path.startswith("_app/"):
            abort(404)

    return _with_headers(make_response(send_file(entry, mimetype="text/html")))


def register_spa(app):
    app.register_blueprint(bp)
