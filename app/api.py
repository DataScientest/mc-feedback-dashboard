"""
API JSON `/api/v1` consommée par le frontend SvelteKit.

Couche fine : chaque route réutilise les fonctions de `backend/` et le
chargement des données de `app/routes.py` sans rien recalculer autrement.
Les seuls calculs propres à ce module sont des agrégations de lecture
(tendances, répartition des notes, sessions récentes) validées le 2026-12-09.

Format des réponses :
    succès  -> {"data": ...}
    erreur  -> {"error": {"code": "...", "message": "..."}}

Sécurité :
    - authentification : même modèle que les pages Jinja (identifiants Nexus
      partagés, cf. `require_global_auth` dans routes.py) ;
    - CSRF : jeton stocké dans la session Flask et recopié dans un cookie
      lisible par le frontend ; toute requête qui modifie l'état doit le
      renvoyer dans l'en-tête `X-CSRF-Token`.
"""

import hmac
import json
import logging
import math
import os
import secrets
import threading
from datetime import datetime, timedelta, timezone
from functools import wraps

import pandas as pd
from flask import Blueprint, current_app, jsonify, request, session

import config
from backend.audit import audit_log
from backend.i18n import tr
from backend.job_state import single_run
from backend.kpi_animators import (
    get_animateurs_plus_de_20_sessions, get_best_mc_animateur,
    get_leaderboard_animateurs, get_leaderboard_animateurs_30j,
    get_masterclasses_by_animateur, get_moyenne_animateur,
    get_moyenne_animateur_30j, get_nb_sessions_animateur,
    get_nb_sessions_animateur_30j, get_position_classement_animateur,
    get_position_classement_animateur_30j, get_worst_mc_animateur,
    wall_of_fame, wall_of_not_fame,
)
from backend.kpi_comments import (
    get_bad_rated_masterclasses, get_comments,
    get_masterclasses_with_negative_feedback,
)
from backend.kpi_masterclass import (
    get_leaderboard_masterclasses, get_leaderboard_masterclasses_30j,
    get_masterclass_plus_de_10_sessions, get_mc_best_animateurs,
    get_moyenne_masterclass, get_nb_sessions_masterclass,
    get_position_classement_masterclass, get_position_classement_masterclass_30j,
)
from backend.kpi_techaway import get_niveau
from backend.nexus_client import (
    get_auth, load_credentials, refresh_data_from_nexus,
    refresh_techaway_from_nexus, save_credentials,
)
from backend.preprocess import missing_raw_columns, read_csv_or_none, rebuild_processed_file
from backend.utils import filter_by_date_range, meeting_mapping, pole_mapping, read_last_update

from . import routes
from .extensions import limiter

bp = Blueprint("api", __name__, url_prefix="/api/v1")

CSRF_COOKIE = "csrf_token"
CSRF_HEADER = "X-CSRF-Token"
_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

# Routes joignables sans identifiants Nexus enregistrés (cf. routes.require_global_auth)
PUBLIC_ENDPOINTS = {"api.csrf", "api.session_info", "api.login"}

# Une date antérieure est une valeur manquante (1970-01-01 dans les exports)
_MIN_VALID_DATE = pd.Timestamp("2000-01-01")

GRADE_COLUMNS = {"animator": "Animator Grade", "content": "Content Grade"}

TECHAWAY_ALL_VERTICALS = [routes.TECHAWAY_HERO, *routes.TECHAWAY_VERTICALS]


# --- Réponses -----------------------------------------------------------------

def ok(data, status=200):
    return jsonify({"data": data}), status


def fail(code, message, status, **extra):
    return jsonify({"error": {"code": code, "message": message, **extra}}), status


def api_view(func):
    """Convertit les cas attendus (pas de données) et les pannes en JSON."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except routes.NoDataError as e:
            return fail("no_data", str(e), 409)
        except Exception:
            current_app.logger.exception("Unhandled API error on %s", request.path)
            return fail("internal", tr(routes.GENERIC_ERROR, routes.GENERIC_ERROR_EN), 500)
    return wrapper


# --- Sérialisation ------------------------------------------------------------

def _date(value):
    """Date ISO 8601, ou None si absente ou factice (1970-01-01)."""
    if value is None:
        return None
    try:
        moment = pd.Timestamp(value)
    except (ValueError, TypeError):
        return None
    if pd.isna(moment) or moment < _MIN_VALID_DATE:
        return None
    return moment.isoformat()


def _num(value, digits=2):
    if value is None:
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else round(v, digits)


def _int(value):
    v = _num(value, 0)
    return None if v is None else int(v)


def _text(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    return str(value)


def _comment_records(comments_df, source_df):
    """Avis de get_comments(), complétés par la note d'animation de la même réponse."""
    if comments_df is None or comments_df.empty:
        return []
    grades = (
        source_df[["User ID", "Meeting ID", "Animator Grade"]]
        .drop_duplicates(subset=["User ID", "Meeting ID"])
    )
    merged = comments_df.merge(grades, on=["User ID", "Meeting ID"], how="left")
    return [
        {
            "meeting_id": _text(r["Meeting ID"]),
            "date": _date(r["Meeting Start Date"]),
            "masterclass": _text(r["Masterclass"]),
            "animator": _text(r["Meeting Animator"]),
            "user_id": _text(r["User ID"]),
            "user_fullname": _text(r["User Fullname"]),
            "comment": _text(r["Comment"]),
            "content_grade": _num(r["Content Grade"]),
            "animator_grade": _num(r["Animator Grade"]),
        }
        for r in merged.to_dict("records")
    ]


# --- CSRF ---------------------------------------------------------------------

def _csrf_token():
    token = session.get(CSRF_COOKIE)
    if not token:
        token = secrets.token_urlsafe(32)
        session[CSRF_COOKIE] = token
    return token


@bp.before_request
def _check_csrf():
    if request.method in _SAFE_METHODS:
        return None
    expected = session.get(CSRF_COOKIE)
    sent = request.headers.get(CSRF_HEADER, "")
    if not expected or not sent or not hmac.compare_digest(expected, sent):
        return fail("csrf", tr("Jeton de sécurité manquant ou expiré. Rechargez la page.",
                                   "Security token missing or expired. Reload the page."), 403)
    return None


@bp.after_request
def _set_csrf_cookie(response):
    response.set_cookie(
        CSRF_COOKIE, _csrf_token(),
        secure=bool(current_app.config.get("SESSION_COOKIE_SECURE")),
        httponly=False,  # lu par le frontend pour remplir l'en-tête
        samesite="Strict",
    )
    response.headers.setdefault("Cache-Control", "no-store")
    return response


@bp.get("/csrf")
def csrf():
    return ok({"csrf_token": _csrf_token()})


# --- Session ------------------------------------------------------------------

@bp.get("/session")
@api_view
def session_info():
    """État de l'application pour le shell du frontend (navigation, en-tête)."""
    theme = config.SEASONAL_THEME
    # Purement visuel : l'écran de connexion porte aussi le thème
    seasonal_theme = theme if theme in config.AVAILABLE_SEASONAL_THEMES else None
    if not load_credentials():
        return ok({"authenticated": False, "seasonal_theme": seasonal_theme})

    has_data, has_techaway = True, False
    try:
        raw = routes._load_processed_df()
        has_techaway = bool(raw["Verticale"].isin(TECHAWAY_ALL_VERTICALS).any())
    except routes.NoDataError:
        has_data = False

    last_update = read_last_update()
    return ok({
        "authenticated": True,
        "lang": session.get("lang_filter", "ALL"),
        # Pas de date de mise à jour sans données : elle serait trompeuse
        "last_update": last_update.isoformat() if last_update and has_data else None,
        "has_data": has_data,
        "has_techaway": has_techaway,
        "seasonal_theme": seasonal_theme,
        "slack_channel": config.SLACK_CHANNEL or None,
    })


@bp.post("/login")
@limiter.limit("5 per minute")
@api_view
def login():
    if load_credentials():
        return ok({"authenticated": True})

    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip()
    password = str(data.get("password", ""))
    if not email or not password:
        return fail("missing_fields", tr("Saisissez l'adresse e-mail et le mot de passe.",
                                                "Enter the email address and password."), 400)

    if not get_auth(email, password):
        audit_log("login_failed")
        return fail("invalid_credentials", tr("Identifiants refusés par Nexus. Vérifiez l'e-mail et le mot de passe.",
                                                       "Nexus rejected these credentials. Check the email and password."), 401)

    save_credentials(email, password)
    audit_log("login_success")
    return ok({"authenticated": True})


@bp.put("/session/language")
@api_view
def set_language():
    lang = str((request.get_json(silent=True) or {}).get("lang", "")).upper()
    if lang not in ("FR", "EN", "ALL"):
        return fail("invalid_lang", tr("Langue attendue : FR, EN ou ALL.", "Expected language: FR, EN or ALL."), 400)
    session["lang_filter"] = lang
    return ok({"lang": lang})


# --- Paramètres de requête -----------------------------------------------------

def _arg_int(name, default, minimum=1, maximum=None):
    value = request.args.get(name, type=int)
    if value is None or value < minimum:
        value = default
    if maximum is not None:
        value = min(value, maximum)
    return value


def _grade_column():
    return GRADE_COLUMNS.get(request.args.get("grade", "animator"), "Animator Grade")


# --- Tableau de bord ------------------------------------------------------------

def _wall_rows(wall):
    if wall is None or wall.empty:
        return []
    return [
        {
            "animator": r["Animateur"],
            "average": _num(r["Moyenne"]),
            "sessions": _int(r["Nb Sessions"]),
            "reviews": _int(r["Nb Avis"]),
            "streak_months": _int(r["Streak"]),
        }
        for r in wall.to_dict("records")
    ]


@bp.get("/dashboard")
@api_view
def dashboard():
    df = routes._load_df()
    feedback = get_masterclasses_with_negative_feedback(df)
    groups = []
    if not isinstance(feedback, str):
        for r in feedback.to_dict("records"):
            groups.append({
                "masterclass": r["Masterclass"],
                "negative_count": _int(r["Nombre Avis Négatifs"]),
                "sessions_30d": _int(r["Nombre Sessions 30j"]),
                "comments": [
                    {
                        "meeting_id": _text(a["Meeting ID"]),
                        "date": _date(a["Meeting Start Date"]),
                        "animator": _text(a["Meeting Animator"]),
                        "comment": _text(a["Comment"]),
                        "user_fullname": _text(a["User Fullname"]),
                        "user_id": _text(a["User ID"]),
                        "content_grade": _num(a["Content Grade"]),
                    }
                    for a in r["Avis Négatifs"]
                ],
            })
    return ok({
        "negative_feedback": groups,
        "top_animators": _wall_rows(wall_of_fame(df)),
        "low_animators": _wall_rows(wall_of_not_fame(df)),
        "thresholds": {"top": 4.8, "low": 4.0, "negative": 3},
    })


# --- Agrégations de tendance (endpoints validés le 2026-12-09) --------------------

def _week_start(moment):
    day = pd.Timestamp(moment).normalize()
    return day - pd.Timedelta(days=day.weekday())


def _period_rows(df, grade_col, freq, periods):
    """
    Moyenne, nombre de notes, de sessions et de notes <= 3 par semaine
    (lundi-dimanche) ou par mois. Renvoie `periods` périodes complètes suivies
    de la période en cours, marquée `complete: false`.
    """
    now = pd.Timestamp(datetime.now())
    if freq == "W":
        current = _week_start(now)
        starts = [current - pd.Timedelta(weeks=i) for i in range(periods, -1, -1)]
        dates = df["Meeting Start Date"]
        key = dates.dt.normalize() - pd.to_timedelta(dates.dt.weekday, unit="D")
    else:
        current = now.normalize().replace(day=1)
        starts = [current - pd.DateOffset(months=i) for i in range(periods, -1, -1)]
        key = df["Meeting Start Date"].dt.to_period("M").dt.to_timestamp()

    scoped = df.assign(_period=key)
    scoped = scoped[scoped["_period"] >= starts[0]]
    grades = pd.to_numeric(scoped[grade_col], errors="coerce")
    grouped = scoped.assign(_grade=grades, _low=(grades <= 3).astype(int)).groupby("_period").agg(
        average=("_grade", "mean"),
        grades=("_grade", "count"),
        sessions=("Meeting ID", "nunique"),
        low_grades=("_low", "sum"),
    )

    rows = []
    for start in starts:
        found = start in grouped.index
        row = grouped.loc[start] if found else None
        rows.append({
            "start": start.date().isoformat(),
            "complete": start != current,
            "average": _num(row["average"]) if found else None,
            "grades": int(row["grades"]) if found else 0,
            "sessions": int(row["sessions"]) if found else 0,
            "low_grades": int(row["low_grades"]) if found else 0,
        })
    return rows


@bp.get("/trends/weekly")
@api_view
def trends_weekly():
    df = routes._load_df()
    weeks = _arg_int("weeks", 12, maximum=104)
    grade_col = _grade_column()
    return ok({"grade": grade_col, "weeks": _period_rows(df, grade_col, "W", weeks)})


@bp.get("/grades/distribution")
@api_view
def grades_distribution():
    df = routes._load_df()
    days = _arg_int("days", 30, maximum=3650)
    grade_col = _grade_column()
    scoped = filter_by_date_range(df, start_date=datetime.now() - timedelta(days=days))
    if request.args.get("masterclass"):
        scoped = scoped[scoped["Masterclass"] == request.args["masterclass"]]
    if request.args.get("animateur"):
        scoped = scoped[scoped["Meeting Animator"] == request.args["animateur"]]

    values = pd.to_numeric(scoped[grade_col], errors="coerce").dropna().round().astype(int)
    counts = values.value_counts()
    return ok({
        "grade": grade_col,
        "days": days,
        "total": int(values.size),
        "counts": [{"grade": g, "count": int(counts.get(g, 0))} for g in range(1, 6)],
    })


# --- Animateurs -------------------------------------------------------------------

def _session_series(df, grade_col="Animator Grade"):
    """Une ligne par session : date, masterclass, animateur, moyenne, nombre et détail des notes."""
    columns = ["Meeting ID", "date", "masterclass", "animator", "average", "grades", "notes"]
    if df.empty:
        return pd.DataFrame(columns=columns)
    return (
        df.groupby("Meeting ID", as_index=False)
        .agg(
            date=("Meeting Start Date", "min"),
            masterclass=("Masterclass", "first"),
            animator=("Meeting Animator", "first"),
            average=(grade_col, "mean"),
            grades=(grade_col, "size"),
            notes=(grade_col, lambda s: [v for v in pd.to_numeric(s, errors="coerce").dropna()]),
        )
        .sort_values("date")
    )[columns]


def _session_rows(sessions):
    return [
        {
            "meeting_id": _text(r["Meeting ID"]),
            "date": _date(r["date"]),
            "masterclass": _text(r["masterclass"]),
            "average": _num(r["average"]),
            "grades": _int(r["grades"]),
            "notes": [_num(v) for v in r["notes"]],
        }
        for r in sessions.to_dict("records")
    ]


@bp.get("/animateurs")
@api_view
def animateurs():
    df = routes._load_df()
    q = (request.args.get("q") or "").strip().lower()
    recent_count = _arg_int("recent", 10, maximum=30)

    col = routes._animator_column(df)
    df_30j = filter_by_date_range(df, start_date=datetime.now() - timedelta(days=routes.ACTIVE_WINDOW_DAYS))
    active = set(df_30j[col].dropna().unique())

    sessions = _session_series(df)
    # Mini-bande de la liste : date et moyenne seulement, la fiche donne le détail
    recent = {
        name: [
            {"date": _date(d), "average": _num(a)}
            for d, a in zip(group["date"].tail(recent_count), group["average"].tail(recent_count))
        ]
        for name, group in sessions.groupby("animator")
    }
    averages_30d = df_30j.groupby(col)["Animator Grade"].mean()

    role_col = "Animator Role" if "Animator Role" in df.columns else None
    if role_col:
        pairs = df[[col, role_col]].dropna().drop_duplicates()
    else:
        pairs = df[[col]].dropna().drop_duplicates().assign(_role="Autres")
    pairs.columns = ["name", "role"]

    grouped = {}
    # Le nom reste tel quel (espaces compris) : il sert de clé pour l'activité,
    # la moyenne, les sessions récentes et la fiche, qui lisent la colonne brute
    for name, role in zip(pairs["name"].astype(str), pairs["role"].astype(str).str.strip()):
        if not name.strip() or not role or (q and q not in name.lower()):
            continue
        grouped.setdefault(role, {})[name] = {
            "email": name,
            "active": name in active,
            "average_30d": _num(averages_30d.get(name)),
            "recent_sessions": recent.get(name, []),
        }

    return ok({
        "query": request.args.get("q", ""),
        "active_window_days": routes.ACTIVE_WINDOW_DAYS,
        "roles": [
            {"role": role, "animateurs": sorted(items.values(), key=lambda x: x["email"].lower())}
            for role, items in sorted(grouped.items(), key=lambda x: x[0].lower())
        ],
    })


def _mc_summary(row):
    if row is None:
        return None
    return {"name": row["Masterclass"], "average": _num(row["Moyenne"]), "sessions": _int(row["Nombre de sessions"])}


@bp.get("/animateurs/<path:email>")
@api_view
def animateur_detail(email):
    df = routes._load_df()
    col = routes._animator_column(df)
    df_anim = df[df[col] == email]
    if df_anim.empty:
        return fail("not_found", tr("Aucun avis pour cet animateur avec les filtres actuels.",
                                           "No reviews for this host with the current filters."), 404)

    days, negative_only, start, end = routes._comment_filters()
    df_30j = filter_by_date_range(df, start_date=datetime.now() - timedelta(days=30))
    sessions = _session_series(df_anim)
    window_sessions = sessions[sessions["date"] >= pd.Timestamp(start)]
    roles = df_anim["Animator Role"].dropna().unique() if "Animator Role" in df_anim.columns else []

    comments_df = get_comments(
        df_anim,
        seuil={1, 2, 3} if negative_only else {1, 2, 3, 4, 5},
        longueur_min_avis=3,
        start_date=start,
        end_date=end,
    )

    average_30d = get_moyenne_animateur_30j(df, email)
    return ok({
        "email": email,
        "role": _text(roles[0]) if len(roles) else None,
        "active": bool((df_30j[col] == email).any()),
        "last_session": _date(sessions["date"].max()),
        "stats": {
            "average": _num(get_moyenne_animateur(df, email)),
            "average_30d": _num(average_30d) if average_30d and average_30d > 0 else None,
            "sessions": _int(get_nb_sessions_animateur(df, email)),
            "sessions_30d": _int(get_nb_sessions_animateur_30j(df, email)),
            "rank": _int(get_position_classement_animateur(df, email)),
            "ranked": int(get_animateurs_plus_de_20_sessions(df)[col].nunique()),
            "rank_min_sessions": 20,
            "rank_30d": _int(get_position_classement_animateur_30j(df, email)),
            "ranked_30d": int(df_30j[col].nunique()),
        },
        "best_masterclass": _mc_summary(get_best_mc_animateur(df, email)),
        "worst_masterclass": _mc_summary(get_worst_mc_animateur(df, email)),
        "masterclasses": [_mc_summary(r) for r in get_masterclasses_by_animateur(df, email).to_dict("records")],
        "recent_sessions": _session_rows(sessions.tail(20)),
        "window": {"days": days, "negative_only": negative_only},
        "sessions": list(reversed(_session_rows(window_sessions))),
        "comments": _comment_records(comments_df, df_anim),
    })


@bp.get("/animateurs/<path:email>/trend")
@api_view
def animateur_trend(email):
    df = routes._load_df()
    df_anim = df[df[routes._animator_column(df)] == email]
    if df_anim.empty:
        return fail("not_found", tr("Aucun avis pour cet animateur avec les filtres actuels.",
                                           "No reviews for this host with the current filters."), 404)
    months = _arg_int("months", 12, maximum=60)
    return ok({"grade": "Animator Grade", "months": _period_rows(df_anim, "Animator Grade", "M", months)})


# --- Masterclasses ------------------------------------------------------------------

@bp.get("/masterclasses")
@api_view
def masterclasses():
    df = routes._load_df()
    col = routes._masterclass_column(df)
    stats = df.groupby(col).agg(average=("Content Grade", "mean"), sessions=("Meeting ID", "nunique"))

    official = set(meeting_mapping.values())
    by_pole, others = {}, []
    for name in sorted(stats.index):
        item = {"name": name, "average": _num(stats.loc[name, "average"]), "sessions": int(stats.loc[name, "sessions"])}
        if name in official:
            for pole in pole_mapping.get(name) or ["Non assigné"]:
                by_pole.setdefault(pole, []).append(item)
        else:
            others.append(item)

    def by_average(items):
        return sorted(items, key=lambda x: (x["average"] is None, -(x["average"] or 0)))

    ordered = sorted(p for p in by_pole if p != "Non assigné")
    if "Non assigné" in by_pole:
        ordered.append("Non assigné")

    poles = []
    for pole in ordered:
        items = by_average(by_pole[pole])
        valid = [i["average"] for i in items if i["average"]]
        poles.append({
            "pole": tr(pole, "Unassigned") if pole == "Non assigné" else pole,
            # Moyenne simple des moyennes de masterclass, comme la page Jinja
            "average": round(sum(valid) / len(valid), 2) if valid else None,
            "masterclasses": items,
        })
    return ok({"grade": "Content Grade", "poles": poles, "others": by_average(others)})


def _animator_rows(table):
    if table is None or table.empty:
        return []
    return [
        {"animator": r["Meeting Animator"], "average": _num(r["Moyenne"]), "sessions": _int(r["Nombre de sessions"])}
        for r in table.to_dict("records")
    ]


@bp.get("/masterclasses/<path:name>")
@api_view
def masterclass_detail(name):
    df = routes._load_df()
    df_mc = df[df["Masterclass"] == name]
    if df_mc.empty:
        return fail("not_found", tr("Aucun avis pour cette masterclass avec les filtres actuels.",
                                           "No reviews for this masterclass with the current filters."), 404)

    days, negative_only, start, end = routes._comment_filters()
    df_30j = filter_by_date_range(df, start_date=datetime.now() - timedelta(days=30))
    average_30d = get_moyenne_masterclass(df_30j, name)
    comments_df = get_comments(
        df_mc,
        seuil={1, 2, 3} if negative_only else {1, 2, 3, 4, 5},
        longueur_min_avis=3,
        start_date=start,
        end_date=end,
    )
    return ok({
        "name": name,
        "poles": pole_mapping.get(name) or [],
        "stats": {
            "average": _num(get_moyenne_masterclass(df, name)),
            "average_30d": _num(average_30d) if average_30d else None,
            "sessions": _int(get_nb_sessions_masterclass(df, name)),
            "sessions_30d": _int(get_nb_sessions_masterclass(df_30j, name)),
            "rank": _int(get_position_classement_masterclass(df, name)),
            "ranked": int(get_masterclass_plus_de_10_sessions(df)["Masterclass"].nunique()),
            "rank_min_sessions": 10,
            "rank_30d": _int(get_position_classement_masterclass_30j(df, name)),
            "ranked_30d": int(df_30j["Masterclass"].nunique()),
        },
        "animators": _animator_rows(get_mc_best_animateurs(df, name)),
        "animators_30d": _animator_rows(get_mc_best_animateurs(df_30j, name)),
        "window": {"days": days, "negative_only": negative_only},
        "comments": _comment_records(comments_df, df_mc),
    })


@bp.get("/masterclasses/<path:name>/trend")
@api_view
def masterclass_trend(name):
    df = routes._load_df()
    df_mc = df[df["Masterclass"] == name]
    if df_mc.empty:
        return fail("not_found", tr("Aucun avis pour cette masterclass avec les filtres actuels.",
                                           "No reviews for this masterclass with the current filters."), 404)
    months = _arg_int("months", 12, maximum=60)
    return ok({"grade": "Content Grade", "months": _period_rows(df_mc, "Content Grade", "M", months)})


# --- Classement -----------------------------------------------------------------------

LEADERBOARD_LABELS_EN = {
    "anim": "Hosts · all time",
    "anim30": "Hosts · last 30 days",
    "mc": "Masterclasses · all time",
    "mc30": "Masterclasses · last 30 days",
}

LEADERBOARD_OPTIONS = {
    "anim": {"label": "Animateurs · historique complet", "type": "animateur", "window": "all"},
    "anim30": {"label": "Animateurs · 30 derniers jours", "type": "animateur", "window": "30d"},
    "mc": {"label": "Masterclasses · historique complet", "type": "masterclass", "window": "all"},
    "mc30": {"label": "Masterclasses · 30 derniers jours", "type": "masterclass", "window": "30d"},
}


def _leaderboard_option(key):
    """Option du classement, libellé dans la langue de l'interface."""
    option = LEADERBOARD_OPTIONS[key]
    return {**option, "label": tr(option["label"], LEADERBOARD_LABELS_EN[key])}


@bp.get("/leaderboard")
@api_view
def leaderboard():
    """Mêmes paramètres et même logique que la page /leaderboard."""
    df = routes._load_df()
    roles = sorted(df["Animator Role"].dropna().astype(str).unique().tolist()) if "Animator Role" in df.columns else []

    min_sessions = request.args.get("min_sessions", default=20, type=int)
    if not min_sessions or min_sessions < 1:
        min_sessions = 20

    selected_roles = [r for r in request.args.getlist("role") if r in roles]
    if not selected_roles and not request.args.get("roles_set"):
        selected_roles = [r for r in routes.DEFAULT_LEADERBOARD_ROLES if r in roles]
    if selected_roles:
        df = df[df["Animator Role"].astype(str).isin(selected_roles)]

    active_only = bool(request.args.get("active_only", type=int)) if request.args.get("active_set") else True
    df_anim = df
    if active_only:
        anim_col = routes._animator_column(df)
        recent = filter_by_date_range(df, start_date=datetime.now() - timedelta(days=routes.ACTIVE_WINDOW_DAYS))
        df_anim = df[df[anim_col].isin(set(recent[anim_col].dropna().unique()))]

    # (construction du tableau, nombre minimum de sessions affiché sur son badge)
    builders = {
        "anim": (lambda: get_leaderboard_animateurs(
            get_animateurs_plus_de_20_sessions(df_anim, min_sessions), min_sessions), min_sessions),
        "anim30": (lambda: get_leaderboard_animateurs_30j(df_anim), 1),
        "mc": (lambda: get_leaderboard_masterclasses(
            get_masterclass_plus_de_10_sessions(df, min_sessions), min_sessions), min_sessions),
        "mc30": (lambda: get_leaderboard_masterclasses_30j(df), None),
    }

    left_key = (request.args.get("left") or "anim").lower()
    right_key = (request.args.get("right") or "anim30").lower()
    left_key = left_key if left_key in builders else "anim"
    right_key = right_key if right_key in builders else "anim30"

    def table(key):
        build, minimum = builders[key]
        result = build()
        rows = []
        if result is not None and not result.empty:
            label_col = result.columns[1]
            rows = [
                {"rank": _int(r["Rang"]), "label": r[label_col], "average": _num(r["Moyenne"])}
                for r in result.to_dict("records")
            ]
        return {"key": key, **_leaderboard_option(key), "min_sessions": minimum, "rows": rows}

    return ok({
        "options": [{"key": k, **_leaderboard_option(k)} for k in LEADERBOARD_OPTIONS],
        "left": table(left_key),
        "right": table(right_key),
        "roles": roles,
        "selected_roles": selected_roles,
        "active_only": active_only,
        "active_window_days": routes.ACTIVE_WINDOW_DAYS,
        "min_sessions": min_sessions,
    })


# --- TechAway --------------------------------------------------------------------------

@bp.get("/techaway")
@api_view
def techaway():
    df = routes._load_df()
    ta = df[df["Verticale"].isin(TECHAWAY_ALL_VERTICALS)]
    if ta.empty:
        return ok({"available": False, "verticals": []})

    vertical_means = ta.groupby("Verticale")["Content Grade"].mean()
    level_means = ta.groupby(["Verticale", ta["Masterclass"].map(get_niveau)])["Content Grade"].mean()
    mc_stats = ta.groupby("Masterclass").agg(average=("Content Grade", "mean"), grades=("Content Grade", "size"))

    def tp_cell(vertical, code, tp):
        name = f"{vertical}-{code} - TP {tp}"
        found = name in mc_stats.index
        return {
            "tp": tp,
            "masterclass": name,
            "average": _num(mc_stats.loc[name, "average"]) if found else None,
            "grades": int(mc_stats.loc[name, "grades"]) if found else 0,
        }

    verticals = []
    for vertical in TECHAWAY_ALL_VERTICALS:
        codes = ("N0",) if vertical == routes.TECHAWAY_HERO else ("N1", "N2", "N3")
        verticals.append({
            "name": vertical,
            "average": _num(vertical_means.get(vertical)),
            "levels": [
                {
                    "code": code,
                    "average": _num(level_means.get((vertical, code[1]))),
                    "tps": [tp_cell(vertical, code, tp) for tp in routes.TECHAWAY_TPS],
                }
                for code in codes
            ],
        })
    return ok({"available": True, "grade": "Content Grade", "verticals": verticals})


# --- Commentaires -------------------------------------------------------------------------

@bp.get("/comments")
@api_view
def comments():
    df = routes._load_df()
    selected = sorted({g for g in request.args.getlist("grades", type=int) if 1 <= g <= 5})
    min_words = request.args.get("min_words", default=3, type=int)
    min_words = 3 if min_words is None or min_words < 0 else min_words
    days = _arg_int("days", 30, maximum=3650)
    end = datetime.now()
    comments_df = get_comments(
        df,
        # Ellipsis = valeur par défaut de get_comments, soit les notes 1 à 3
        seuil=selected if selected else ...,
        longueur_min_avis=min_words,
        start_date=end - timedelta(days=days),
        end_date=end,
    )
    return ok({
        "filters": {"grades": selected or [1, 2, 3], "min_words": min_words, "days": days},
        "comments": _comment_records(comments_df, df),
    })


# --- Import de fichiers -----------------------------------------------------------------------

@bp.post("/upload")
@api_view
def upload():
    """Même validation que la page /upload : extension, CSV lisible, colonnes Nexus."""
    provided = {
        field: request.files[field]
        for field in routes._UPLOAD_FIELDS
        if request.files.get(field) and request.files[field].filename
    }
    if not provided:
        return fail("no_file", tr("Choisissez au moins un fichier CSV (FR ou EN).", "Choose at least one CSV file (FR or EN)."), 400)

    upload_dir = routes._upload_dir()
    saved, rejected = [], []
    for field, file_storage in provided.items():
        filename = file_storage.filename or ""
        if not routes.allowed_file(filename):
            rejected.append({"field": field, "file": filename, "reason": tr("Seuls les fichiers .csv sont acceptés.", "Only .csv files are accepted.")})
            continue

        # Écriture temporaire puis validation : un fichier hors format ne
        # remplace jamais la source précédente.
        destination = upload_dir / routes._UPLOAD_FIELDS[field]
        tmp_path = upload_dir / f"{routes._UPLOAD_FIELDS[field]}.part"
        file_storage.save(str(tmp_path))

        df = read_csv_or_none(tmp_path)
        if df is None:
            tmp_path.unlink(missing_ok=True)
            rejected.append({"field": field, "file": filename, "reason": tr("CSV illisible.", "Unreadable CSV.")})
            continue

        missing = missing_raw_columns(df)
        if missing:
            tmp_path.unlink(missing_ok=True)
            shown = ", ".join(missing[:3]) + ("..." if len(missing) > 3 else "")
            rejected.append({
                "field": field, "file": filename,
                "reason": tr(f"Ce n'est pas un export Nexus Insights (colonnes manquantes : {shown}).",
                             f"This is not a Nexus Insights export (missing columns: {shown})."),
            })
            continue

        os.replace(tmp_path, destination)
        saved.append({"field": field, "file": filename})

    if not saved:
        return fail("invalid_files", tr("Aucun fichier valide n'a été importé.", "No valid file was imported."), 400, rejected=rejected)

    # Retraitement de toutes les sources présentes, comme la page /upload
    if rebuild_processed_file() is None:
        return fail("empty_result", tr("Les fichiers importés n'ont produit aucune donnée après traitement.",
                                           "The imported files produced no data after processing."),
                    422, rejected=rejected)

    audit_log("files_uploaded", ", ".join(routes._UPLOAD_FIELDS[s["field"]] for s in saved))
    return ok({"saved": saved, "rejected": rejected})


# --- Actualisation depuis Nexus ----------------------------------------------------------------

REFRESH_TARGETS = {
    "data": (refresh_data_from_nexus, routes._REFRESH_STATE_FILE, ""),
    "techaway": (refresh_techaway_from_nexus, routes._REFRESH_STATE_FILE_TA, "TechAway "),
}


@bp.get("/refresh/<target>")
@api_view
def refresh_status(target):
    if target not in REFRESH_TARGETS:
        return fail("not_found", tr("Actualisation inconnue.", "Unknown refresh."), 404)
    return ok(routes.localized_refresh_state(routes._read_refresh_state(REFRESH_TARGETS[target][1])))


@bp.post("/refresh/<target>")
@limiter.limit("10 per minute")
@api_view
def refresh_start(target):
    """Même logique que /refresh_data et /refresh_techaway."""
    if target not in REFRESH_TARGETS:
        return fail("not_found", tr("Actualisation inconnue.", "Unknown refresh."), 404)
    fetch, state_file, subject = REFRESH_TARGETS[target]

    state = routes._read_refresh_state(state_file)
    if state.get("status") == "running":
        return ok(routes.localized_refresh_state(state))

    data = request.get_json(silent=True) or {}
    if data.get("email") and data.get("password"):
        save_credentials(str(data["email"]).strip(), str(data["password"]))
    if not load_credentials():
        return ok({"status": "credentials_required", "message": tr("Identifiants Nexus requis.", "Nexus credentials required.")})

    audit_log(f"refresh_{target}_started")
    routes._write_refresh_state("running", "Démarrage du téléchargement...", state_file, "Starting the download...")
    threading.Thread(
        target=routes._run_refresh_in_background, args=(fetch, state_file, target, subject), daemon=True
    ).start()
    return ok({"status": "running", "message": tr("Téléchargement des données en cours...", "Downloading data...")}, 202)


# --- Récaps Slack -----------------------------------------------------------------------------------

SLACK_LABELS_EN = {
    "wof": "Hosts above 4.8 over 30 days",
    "wos": "Hosts below 4.0 over 30 days",
    "bad": "Least appreciated sessions of the week",
}

SLACK_LABELS = {
    "wof": "Animateurs au-dessus de 4,8 sur 30 jours",
    "wos": "Animateurs sous 4,0 sur 30 jours",
    "bad": "Sessions peu appréciées de la semaine",
}


def _slack_preview_items(action, df):
    if action in ("wof", "wos"):
        return _wall_rows(wall_of_fame(df) if action == "wof" else wall_of_not_fame(df))
    sessions = get_bad_rated_masterclasses(df)
    if sessions is None or sessions.empty:
        return []
    return [
        {
            "meeting_id": _text(r["Meeting ID"]),
            "masterclass": _text(r["Masterclass"]),
            "animator": _text(r["Meeting Animator"]),
            "date": _date(r["Meeting Start Date"]),
            "average": _num(r["Moyenne Content Grade"]),
            "reviews": _int(r["Nombre Avis"]),
        }
        for r in sessions.to_dict("records")
    ]


@bp.get("/slack/preview")
@api_view
def slack_preview():
    """Ce que l'envoi publierait, sans rien publier."""
    action = request.args.get("action", "")
    if action not in routes.SLACK_SENDERS:
        return fail("invalid_action", tr("Récap inconnu.", "Unknown recap."), 400)
    df = routes._load_df()
    return ok({
        "action": action,
        "label": tr(SLACK_LABELS[action], SLACK_LABELS_EN[action]),
        "channel": config.SLACK_CHANNEL or None,
        "items": _slack_preview_items(action, df),
    })


@bp.post("/slack/send")
@api_view
def slack_send():
    action = str((request.get_json(silent=True) or {}).get("action", ""))
    sender = routes.SLACK_SENDERS.get(action)
    if sender is None:
        return fail("invalid_action", tr("Récap inconnu.", "Unknown recap."), 400)
    if not config.SLACK_CHANNEL:
        return fail("no_channel", tr("Aucun canal Slack n'est configuré (SLACK_CHANNEL).",
                                           "No Slack channel is configured (SLACK_CHANNEL)."), 409)

    send, _message = sender
    # Même verrou que la page Jinja : un double envoi est impossible
    with single_run(f"slack_{action}") as acquired:
        if not acquired:
            return fail("busy", tr("Un envoi de ce récap est déjà en cours : rien n'a été renvoyé.",
                                       "This recap is already being sent: nothing was sent again."), 409)
        send(routes._load_df())
        audit_log("slack_message_sent", action)
    return ok({"action": action, "channel": config.SLACK_CHANNEL, "sent": True})


@bp.post("/slack/ping")
@limiter.limit("5 per minute")
@api_view
def slack_ping():
    """Message « test » dans le canal configuré, pour vérifier la connexion Slack."""
    if not config.SLACK_CHANNEL:
        return fail("no_channel", tr("Aucun canal Slack n'est configuré (SLACK_CHANNEL).",
                                           "No Slack channel is configured (SLACK_CHANNEL)."), 409)
    from slack_sdk.errors import SlackApiError

    from .slack_handler import post_message
    try:
        post_message("test", config.SLACK_CHANNEL, fallback_text="test")
    except SlackApiError as e:
        return fail("slack_error", tr(f"Slack a refusé le message : {e.response.get('error', 'erreur inconnue')}.",
                                     f"Slack rejected the message: {e.response.get('error', 'unknown error')}."), 502)
    audit_log("slack_ping_sent")
    return ok({"channel": config.SLACK_CHANNEL, "sent": True})


# --- Pages vues ---------------------------------------------------------------------------------

# Route de l'application -> (endpoint historique, paramètre d'URL) : `make visits`
# (backend/visit_stats.py) garde les mêmes libellés qu'avec les pages Jinja.
VISIT_ROUTES = {
    "/": ("main.dashboard", None),
    "/commentaires": ("main.commentaires", None),
    "/classement": ("main.leaderboard", None),
    "/animateurs": ("main.animateurs", None),
    "/animateurs/[email]": ("main.animateur_detail", ("email", "animateur")),
    "/masterclasses": ("main.masterclasses", None),
    "/masterclasses/[name]": ("main.masterclass_detail", ("name", "masterclass")),
    "/techaway": ("main.techaway", None),
    "/slack": ("main.slack_bot", None),
    "/importer": ("main.upload_files", None),
}


@bp.post("/visit")
@limiter.limit("120 per minute")
@api_view
def visit():
    """Une navigation dans l'application, consignée comme l'était une page vue."""
    data = request.get_json(silent=True) or {}
    known = VISIT_ROUTES.get(str(data.get("route") or ""))
    if known is None:
        return ("", 204)
    endpoint, param = known
    args = {}
    if param:
        value = (data.get("params") or {}).get(param[0])
        if not isinstance(value, str) or not value or len(value) > 300:
            return ("", 204)
        args[param[1]] = value
    logging.getLogger("visits").info(json.dumps({
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "endpoint": endpoint,
        "path": str(data.get("path") or "")[:500],
        "args": args,
    }, ensure_ascii=False))
    return ("", 204)


def register_api(app):
    app.register_blueprint(bp)
