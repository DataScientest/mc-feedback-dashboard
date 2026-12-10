"""
Langue de l'interface côté serveur (français par défaut, anglais en option).

Le frontend garde le choix dans le cookie `ui_lang` (cf.
frontend/src/lib/i18n.svelte.ts) ; le serveur le relit pour traduire les
messages qu'il renvoie à l'écran. Les messages Slack, les journaux et l'audit
restent en français.

Usage : tr("Connexion requise.", "Sign-in required.")
"""

from flask import has_request_context, request

COOKIE = "ui_lang"
LOCALES = ("fr", "en")


def ui_locale() -> str:
    """'en' si le cookie le demande, 'fr' sinon (y compris hors requête)."""
    if not has_request_context():
        return "fr"
    return "en" if request.cookies.get(COOKIE) == "en" else "fr"


def tr(fr: str, en: str) -> str:
    """Texte selon la langue de l'interface : français, anglais."""
    return en if ui_locale() == "en" else fr
