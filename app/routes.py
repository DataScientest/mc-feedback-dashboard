import os
import json
import logging
from pathlib import Path
from urllib.parse import quote, urlencode

import pandas as pd
from flask import (
    Blueprint, current_app, jsonify, redirect, request, session,
)
from datetime import datetime, timedelta

from backend.preprocess import PROCESSED_PATH, light_preprocess, rebuild_processed_file
from backend.kpi_animators import *
from backend.kpi_masterclass import *
from backend.kpi_comments import *
from backend.kpi_techaway import *
from backend.reporting import *
from backend.nexus_client import load_credentials
from backend.i18n import tr

log = logging.getLogger(__name__)

GENERIC_ERROR = "Une erreur interne est survenue."
GENERIC_ERROR_EN = "An internal error occurred."


class NoDataError(Exception):
    """
    Aucune donnée exploitable à afficher.

    Ce n'est pas une panne : l'utilisateur doit simplement importer des CSV
    (page /upload) ou lancer une actualisation. Les vues l'attrapent pour
    afficher no_data.html plutôt qu'une erreur 500.
    """





ALLOWED_EXTENSIONS = {"csv"}
bp = Blueprint("main", __name__)





@bp.before_app_request
def require_global_auth():
    # Allow static files and the login route itself
    from .api import PUBLIC_ENDPOINTS
    if request.endpoint and (
        request.endpoint.startswith('static') or
        request.endpoint.startswith('legacy.') or
        request.endpoint in PUBLIC_ENDPOINTS or
        request.endpoint.startswith('spa.') or
        request.endpoint.endswith('.static')
    ):
        return

    creds = load_credentials()
    if not creds:
        if request.path.startswith("/api/v1/"):
            return jsonify({"error": {"code": "auth_required", "message": tr("Connexion requise.", "Sign-in required.")}}), 401
        if request.path.startswith("/api/") or "/api/" in request.path or request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:
            return jsonify({"success": False, "error": tr("Authentification requise.", "Authentication required.")}), 401
        # Écran de connexion de l'application, puis retour à la page demandée
        return redirect(f"/connexion?suite={quote(request.full_path.rstrip('?'), safe='/')}")



# File-based state so all Gunicorn worker processes see the same status
_REFRESH_STATE_FILE = "data/refresh_state.json"
_REFRESH_STATE_FILE_TA = "data/refresh_state_ta.json"


def _write_refresh_state(status, message="", path=_REFRESH_STATE_FILE, message_en=None):
    """
    Écrit l'état de l'actualisation. Le thread d'arrière-plan n'a pas de
    requête, donc pas de langue : on stocke les deux textes, et l'API choisit
    à la lecture (cf. localized_refresh_state).
    """
    os.makedirs("data", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"status": status, "message": message, "message_en": message_en or message}, f)

def _read_refresh_state(path=_REFRESH_STATE_FILE):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"status": "idle", "message": ""}


def localized_refresh_state(state):
    """État tel que renvoyé au frontend : {status, message} dans la langue de l'interface."""
    message = state.get("message", "")
    return {
        "status": state.get("status", "idle"),
        "message": tr(message, state.get("message_en") or message),
    }

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _reprocess_source_files() -> bool:
    """Retraite les CSV bruts du disque ; False si rien d'exploitable."""
    return rebuild_processed_file() is not None


def _run_refresh_in_background(fetch, state_file, key, subject):
    """Télécharge depuis Nexus puis retraite les CSV, dans un thread dédié."""
    def report(status, message, message_en):
        _write_refresh_state(status, message, state_file, message_en)

    report("running", f"Téléchargement des données {subject}en cours...", f"Downloading {subject}data...")
    try:
        if not fetch():
            report("error", "Échec du téléchargement via l'API Nexus.", "Download via the Nexus API failed.")
            return

        report("running", "Traitement des données...", "Processing data...")
        if _reprocess_source_files():
            report("success", "Données mises à jour avec succès !", "Data updated successfully!")
        else:
            report("error", "Aucune donnée après le traitement.", "No data after processing.")
    except Exception as e:
        log.exception("Background %s refresh failed", key)
        msg = str(e).lower()
        if "credentials" in msg or "auth" in msg or "invalid" in msg:
            report("credentials_required", "Identifiants requis ou invalides.",
                   "Credentials missing or invalid.")
        else:
            report("error", "Une erreur interne est survenue pendant l'actualisation.",
                   "An internal error occurred during the refresh.")












def _upload_dir() -> Path:
    p = Path(current_app.config.get("UPLOAD_FOLDER", "data/uploads"))
    p.mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    return p

def _processed_path() -> Path:
    return PROCESSED_PATH


# Cache du CSV traité, invalidé dès que le fichier change sur le disque.
# light_preprocess() copie le DataFrame avant de le modifier, l'objet mis en
# cache n'est donc jamais muté par les vues.
_processed_cache = {"signature": None, "df": None}


# Colonnes produites par preprocess_data() et utilisées par les vues : sans
# elles, le fichier n'est pas un export traité et aucune page n'est calculable.
_REQUIRED_COLUMNS = (
    "Comment", "Meeting Animator", "Meeting Start Date", "Meeting Name",
    "Meeting ID", "User ID", "Animator Grade", "Content Grade",
    "Masterclass", "Verticale",
)


def _load_processed_df() -> pd.DataFrame:
    path = _processed_path()
    if not path.exists():
        raise NoDataError(tr("Aucun fichier de données n'a encore été importé.",
                              "No data file has been imported yet."))

    stat = path.stat()
    signature = (stat.st_mtime_ns, stat.st_size)
    if _processed_cache["signature"] != signature:
        try:
            df = pd.read_csv(path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError) as e:
            # Fichier vide ou tronqué : typiquement une actualisation interrompue.
            _processed_cache.update(signature=None, df=None)
            raise NoDataError(tr("Le fichier de données est vide ou illisible.",
                                  "The data file is empty or unreadable.")) from e
        _processed_cache["df"] = df
        _processed_cache["signature"] = signature
        log.info("merged_processed.csv rechargé (%d lignes)", len(df))

    df = _processed_cache["df"]
    if df.empty:
        raise NoDataError(tr("Le fichier de données ne contient aucune ligne.", "The data file has no rows."))

    missing = [c for c in _REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        shown = ", ".join(missing[:3]) + ("..." if len(missing) > 3 else "")
        raise NoDataError(tr(
            f"Le fichier de données ne contient pas les colonnes attendues ({shown}). "
            "Il ne s'agit probablement pas d'un export Nexus Insights traité.",
            f"The data file is missing the expected columns ({shown}). "
            "It is probably not a processed Nexus Insights export.",
        ))
    return df


def _load_df():
    """DataFrame prêt à l'emploi pour les vues (lecture + filtre de langue)."""
    df = light_preprocess(_load_processed_df())
    if df.empty:
        lang = session.get("lang_filter", "ALL")
        if lang in ("FR", "EN"):
            raise NoDataError(tr(f"Aucune donnée pour le filtre de langue « {lang} ».",
                                  f"No data for the language filter “{lang}”."))
        raise NoDataError(tr("Aucune donnée exploitable après traitement du fichier.",
                              "No usable data after processing the file."))
    return df


def _column(df: pd.DataFrame, candidates, expected: str) -> str:
    for c in candidates:
        if c in df.columns:
            return c
    raise KeyError(
        f"Colonne '{expected}' introuvable. Colonnes disponibles : {df.columns.tolist()}"
    )


def _animator_column(df: pd.DataFrame) -> str:
    return _column(
        df,
        ["meeting_animator", "Meeting Animator", "meeting_animator_email", "Meeting Animator Email"],
        "Meeting Animator",
    )


def _masterclass_column(df: pd.DataFrame) -> str:
    return _column(df, ["Masterclass", "MC", "masterclass", "mc"], "Masterclass")




def _comment_filters():
    """Filtres communs aux pages qui listent des avis : période et notes négatives."""
    days = max(1, request.args.get("days", default=30, type=int) or 30)
    negative_only = bool(request.args.get("negative_only", type=int))
    end_date = datetime.now()
    return days, negative_only, end_date - timedelta(days=days), end_date





# Champ du formulaire d'upload -> fichier source standardisé. Écrire sous ces
# noms permet à l'upload manuel et au téléchargement Nexus d'alimenter
# exactement les mêmes sources, retraitées ensemble.
_UPLOAD_FIELDS = {
    "mc_file_fr": "post_meeting_masterclass.csv",
    "mc_file_en": "post_meeting_masterclass_en.csv",
    "ta_file_fr": "techaway_post_tp.csv",
    "ta_file_en": "techaway_post_tp_en.csv",
}
















# Rôles affichés par défaut dans le leaderboard
DEFAULT_LEADERBOARD_ROLES = ["Expert"]

# Fenêtre au-delà de laquelle un animateur est considéré comme inactif
ACTIVE_WINDOW_DAYS = 30






SLACK_SENDERS = {
    "wof": (send_top_animators_message, "Message Wall of Fame envoyé sur Slack."),
    "wos": (send_not_top_animators_message, "Message Wall of Not Fame envoyé sur Slack."),
    "bad": (send_bad_sessions, "Récap commentaires négatifs envoyé sur Slack."),
}




TECHAWAY_HERO = "TECHFORALL"
TECHAWAY_VERTICALS = ["DATAANALYSIS", "PROGRAMING", "NOCODE", "CYBERSECURITY", "AI"]
TECHAWAY_TPS = [1, 2, 3, 4]
















# --- Anciennes adresses ----------------------------------------------------------
# L'interface est l'application SvelteKit servie par app/spa.py. Les adresses
# des anciennes pages Jinja (favoris, liens partagés) mènent à leur équivalent.
legacy = Blueprint("legacy", __name__)

_LEGACY_PAGES = {
    "/dashboard": "/",
    "/leaderboard": "/classement",
    "/slack_bot": "/slack",
    "/upload": "/importer",
    "/login": "/connexion",
}


# Anciens paramètres d'URL -> nouveaux, pour garder les filtres des favoris
_LEGACY_PARAMS = {
    "/classement": {"left": "gauche", "right": "droite", "min_sessions": "min", "role": "roles"},
    "detail": {"days": "jours", "negative_only": "negatifs"},
}


def _legacy_redirect(target, params=None):
    """Redirige en traduisant les paramètres connus ; les autres sont abandonnés."""
    pairs = []
    for old, new in (params or {}).items():
        pairs += [(new, v) for v in request.args.getlist(old)]
    if params is _LEGACY_PARAMS["/classement"]:
        # Ancien formulaire : active_set=1 signalait la case « actifs » présente
        if request.args.get("active_set") and request.args.get("active_only", "0") in ("", "0"):
            pairs.append(("actifs", "0"))
        if request.args.get("roles_set") and not request.args.getlist("role"):
            pairs.append(("roles", ""))
    query = urlencode(pairs)
    return redirect(target + (f"?{query}" if query else ""), code=302)


for _old, _new in _LEGACY_PAGES.items():
    legacy.add_url_rule(
        _old,
        endpoint=_old.strip("/"),
        view_func=lambda _new=_new: _legacy_redirect(_new, _LEGACY_PARAMS.get(_new)),
    )


@legacy.route("/animateur/<path:animateur>")
def animateur(animateur):
    return _legacy_redirect(f"/animateurs/{quote(animateur, safe='')}", _LEGACY_PARAMS["detail"])


@legacy.route("/masterclass/<path:masterclass>")
def masterclass(masterclass):
    return _legacy_redirect(f"/masterclasses/{quote(masterclass, safe='')}", _LEGACY_PARAMS["detail"])


@legacy.route("/v2", defaults={"path": ""})
@legacy.route("/v2/<path:path>")
def preview(path):
    """Adresses de la phase de migration, quand l'application était sous /v2."""
    query = request.query_string.decode()
    return redirect(f"/{path}" + (f"?{query}" if query else ""), code=302)


def register_routes(app):
    app.register_blueprint(bp)
    app.register_blueprint(legacy)
