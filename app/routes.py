import os
import json
import math
import logging
import threading
from pathlib import Path
from urllib.parse import quote

import pandas as pd
from flask import (
    Blueprint, current_app, flash, jsonify, redirect, render_template,
    request, session, url_for,
)
from datetime import datetime, timedelta

from backend.preprocess import (
    PROCESSED_PATH, light_preprocess, missing_raw_columns, read_csv_or_none,
    rebuild_processed_file,
)
from backend.kpi_animators import *
from backend.kpi_masterclass import *
from backend.kpi_comments import *
from backend.kpi_techaway import *
from backend.reporting import *
from backend.utils import meeting_mapping, pole_mapping, format_paris, read_last_update
from backend.nexus_client import load_credentials, save_credentials, get_auth, refresh_data_from_nexus, refresh_techaway_from_nexus
from backend.audit import audit_log
from backend.job_state import single_run
from .extensions import limiter

log = logging.getLogger(__name__)

GENERIC_ERROR = "Une erreur interne est survenue."


class NoDataError(Exception):
    """
    Aucune donnée exploitable à afficher.

    Ce n'est pas une panne : l'utilisateur doit simplement importer des CSV
    (page /upload) ou lancer une actualisation. Les vues l'attrapent pour
    afficher no_data.html plutôt qu'une erreur 500.
    """


def _no_data(reason=None):
    """Page d'accueil « aucune donnée » : explique quoi faire, sans alarmer."""
    return render_template("no_data.html", reason=str(reason) if reason else None), 200


def _internal_error(context: str):
    """Log the full traceback server-side, show a friendly page to the user."""
    current_app.logger.exception(context)
    return render_template("error.html", status_code=500, message=GENERIC_ERROR), 500

ALLOWED_EXTENSIONS = {"csv"}
bp = Blueprint("main", __name__)


@bp.app_context_processor
def inject_last_update():
    """Date de dernière mise à jour (heure de Paris) affichée dans la barre de navigation."""
    return {"last_update": format_paris(read_last_update())}


@bp.app_template_filter("date_fr")
def date_fr(value, with_time=False):
    """Formatte une date pour l'affichage : 05/10/2023 (ou 05/10/2023 14:30)."""
    if value is None or value == "":
        return ""
    try:
        moment = pd.to_datetime(value)
    except (ValueError, TypeError):
        return str(value)
    if pd.isna(moment):
        return ""
    return moment.strftime("%d/%m/%Y %H:%M" if with_time else "%d/%m/%Y")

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
            return jsonify({"error": {"code": "auth_required", "message": "Connexion requise."}}), 401
        if request.path.startswith("/api/") or "/api/" in request.path or request.headers.get("X-Requested-With") == "XMLHttpRequest" or request.is_json:
            return jsonify({"success": False, "error": "Authentication required."}), 401
        # Écran de connexion de l'application, puis retour à la page demandée
        return redirect(f"/connexion?suite={quote(request.full_path.rstrip('?'), safe='/')}")



# File-based state so all Gunicorn worker processes see the same status
_REFRESH_STATE_FILE = "data/refresh_state.json"
_REFRESH_STATE_FILE_TA = "data/refresh_state_ta.json"


def _write_refresh_state(status, message="", path=_REFRESH_STATE_FILE):
    os.makedirs("data", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"status": status, "message": message}, f)

def _read_refresh_state(path=_REFRESH_STATE_FILE):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"status": "idle", "message": ""}

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _reprocess_source_files() -> bool:
    """Retraite les CSV bruts du disque ; False si rien d'exploitable."""
    return rebuild_processed_file() is not None


def _run_refresh_in_background(fetch, state_file, key, subject):
    """Télécharge depuis Nexus puis retraite les CSV, dans un thread dédié."""
    def report(status, message):
        _write_refresh_state(status, message, state_file)

    report("running", f"Téléchargement des données {subject}en cours...")
    try:
        if not fetch():
            report("error", "Échec du téléchargement via l'API Nexus.")
            return

        report("running", "Traitement des données...")
        if _reprocess_source_files():
            report("success", "Données mises à jour avec succès !")
        else:
            report("error", "Aucune donnée après le traitement.")
    except Exception as e:
        log.exception("Background %s refresh failed", key)
        msg = str(e).lower()
        if "credentials" in msg or "auth" in msg or "invalid" in msg:
            report("credentials_required", "Identifiants requis ou invalides.")
        else:
            report("error", "Une erreur interne est survenue pendant l'actualisation.")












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
        raise NoDataError("Aucun fichier de données n'a encore été importé.")

    stat = path.stat()
    signature = (stat.st_mtime_ns, stat.st_size)
    if _processed_cache["signature"] != signature:
        try:
            df = pd.read_csv(path)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError) as e:
            # Fichier vide ou tronqué : typiquement une actualisation interrompue.
            _processed_cache.update(signature=None, df=None)
            raise NoDataError("Le fichier de données est vide ou illisible.") from e
        _processed_cache["df"] = df
        _processed_cache["signature"] = signature
        log.info("merged_processed.csv rechargé (%d lignes)", len(df))

    df = _processed_cache["df"]
    if df.empty:
        raise NoDataError("Le fichier de données ne contient aucune ligne.")

    missing = [c for c in _REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        shown = ", ".join(missing[:3]) + ("..." if len(missing) > 3 else "")
        raise NoDataError(
            f"Le fichier de données ne contient pas les colonnes attendues ({shown}). "
            "Il ne s'agit probablement pas d'un export Nexus Insights traité."
        )
    return df


def _load_df():
    """DataFrame prêt à l'emploi pour les vues (lecture + filtre de langue)."""
    df = light_preprocess(_load_processed_df())
    if df.empty:
        lang = session.get("lang_filter", "ALL")
        if lang in ("FR", "EN"):
            raise NoDataError(f"Aucune donnée pour le filtre de langue « {lang} ».")
        raise NoDataError("Aucune donnée exploitable après traitement du fichier.")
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


def _table_payload(d) -> dict:
    """Sérialise un DataFrame pour la macro data_table du template."""
    if d is None or getattr(d, "empty", True):
        return {"columns": [], "rows": []}
    return {"columns": list(d.columns), "rows": d.to_dict(orient="records")}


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


def _score(val):
    """Note exploitable (float) ou None si absente/NaN."""
    if val is None:
        return None
    try:
        v = float(val)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def _tile_style_and_label(val):
    """Convertit une note (1..5) en couleur HSL + libellé 'x.xx/5'."""
    v = _score(val)
    if v is None:
        return "background: #9ca3af;", "-"
    v = max(1.0, min(5.0, v))
    hue = int(round((v / 5.0) * 120))  # 1 -> rouge, 5 -> vert
    return f"background: hsl({hue}, 70%, 45%);", f"{v:.2f}/5"


def _fill_style(val):
    """Remplissage vertical proportionnel à la note (2.5 -> 50%, 4.0 -> 80%)."""
    v = _score(val)
    pct = 0.0 if v is None else max(0.0, min(5.0, v)) / 5.0 * 100.0
    return (
        f"background: linear-gradient(to top, "
        f"#16a34a {pct:.0f}%, #f3f4f6 {pct:.0f}%); "
        f"border: 1px solid #e5e7eb;"
    )


def _tp_meta(val):
    v = _score(val)
    pct = 0 if v is None else int(round(max(0.0, min(5.0, v)) / 5.0 * 100))
    return {"pct": pct, "label": "-" if v is None else f"{v:.2f}/5"}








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


def _legacy_redirect(target):
    return redirect(target, code=302)


for _old, _new in _LEGACY_PAGES.items():
    legacy.add_url_rule(
        _old, endpoint=_old.strip("/"), view_func=lambda _new=_new: _legacy_redirect(_new)
    )


@legacy.route("/animateur/<path:animateur>")
def animateur(animateur):
    return _legacy_redirect(f"/animateurs/{quote(animateur, safe='')}")


@legacy.route("/masterclass/<path:masterclass>")
def masterclass(masterclass):
    return _legacy_redirect(f"/masterclasses/{quote(masterclass, safe='')}")


@legacy.route("/v2", defaults={"path": ""})
@legacy.route("/v2/<path:path>")
def preview(path):
    """Adresses de la phase de migration, quand l'application était sous /v2."""
    query = request.query_string.decode()
    return _legacy_redirect(f"/{path}" + (f"?{query}" if query else ""))


def register_routes(app):
    app.register_blueprint(bp)
    app.register_blueprint(legacy)
