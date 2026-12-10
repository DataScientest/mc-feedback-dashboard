# Dashboard MC & Animateurs - Flask App

Application Flask pour suivre la qualité des **masterclasses** et des **animateurs** : tableau de bord, commentaires, classements (historique et 30 jours), fiches animateur et masterclass, TechAway, récaps Slack et import des exports Nexus. Elle inclut également un module de réévaluation du temps des exercices.

L'interface est une application SvelteKit (dossier `frontend/`), compilée en fichiers statiques et servie par Flask. Elle lit les données via une API JSON en lecture seule (`/api/v1`). Les calculs, les données et le bot Slack restent en Python.

---

## Fonctionnalités

* **Authentification globale partagée** : une seule connexion Nexus déverrouille l'application pour tous les utilisateurs, de façon permanente
* **Tableau de bord** : avis de 3 ou moins des 7 derniers jours groupés par masterclass, la semaine en chiffres (dernière semaine complète comparée à la précédente), tendance hebdomadaire et répartition des notes d'animation, animateurs au-dessus de 4,8 et sous 4,0 sur 30 jours
* **Commentaires** : filtres par note de la masterclass, période (7 à 180 jours) et longueur minimale ; les filtres sont gardés dans l'URL
* **Classement** : deux classements côte à côte (animateurs ou masterclasses, historique ou 30 jours), sessions minimum, animateurs actifs, rôles, et écart entre le rang sur 30 jours et le rang historique
* **Animateurs** : liste groupée par rôle avec recherche, dernières sessions et note sur 30 jours ; fiche animateur (statistiques, tendance mensuelle, sessions, masterclasses animées, avis)
* **Masterclasses** : liste par pôle avec recherche ; fiche masterclass (note de la masterclass, tendance, animateurs, avis)
* **TechAway** : note de contenu par verticale, niveau et TP
* **Filtre de langue** (Toutes / FR / EN) sur toutes les pages, et date des données toujours visible
* **Notes** : la note d'animation partout, sauf pour juger une masterclass elle-même (liste et fiche masterclass, TechAway, filtre des commentaires) où c'est la note de la masterclass. Une échelle fixe de 1 à 5, avec seuils à 3, 4 et 4,8 ; la note est toujours écrite en chiffres
* **Thème saisonnier** optionnel (`SEASONAL_THEME=christmas`) : chargé à la demande, aucun octet téléchargé quand il est désactivé
* **Récaps Slack** :
  * Aperçu des 3 récaps (animateurs au-dessus de 4,8, sous 4,0, sessions peu appréciées), envoi après confirmation qui nomme le canal
  * Récap hebdomadaire automatique des commentaires négatifs, le lundi à 05:00
    (heure de Paris). Le créneau est revérifié chaque jour à 05:00 et au
    démarrage de l'app : un envoi manqué (API Nexus indisponible, conteneur
    arrêté) est rattrapé, et l'horodatage `data/last_weekly_report.txt` garantit
    un seul envoi par semaine.
* **Time Reevaluation (Time Reeval)** :
  * Comparaison du temps recommande et reel pour les exercices
  * Ajout de sources de donnees par User ID ou Cohort ID
  * Chargement rapide de cohortes echantillons predefinies
  * Graphiques interactifs et table de details triable

---

## Sécurité

* **Identifiants chiffrés au repos** : les identifiants Nexus partagés sont stockés chiffrés (Fernet) dans `data/credentials.json`. La clé vient de la variable d'environnement `CREDENTIALS_KEY` (générée automatiquement et ajoutée au `.env` si absente). Un ancien fichier en clair est migré automatiquement à la première lecture.
* **Reverse proxy nginx** : seul nginx est exposé publiquement ; l'app Flask n'est joignable que via le réseau interne Docker. Par défaut en HTTP (`deploy/nginx.http.conf`) ; avec un domaine + certificat, passer sur `deploy/nginx.conf` et `ENFORCE_HTTPS=true` pour forcer HTTPS + HSTS (voir DEPLOYMENT.md).
* **Anti-brute-force** : la connexion est limitée à 5 tentatives/minute par IP (Flask-Limiter), les POST d'actualisation à 10/minute.
* **Session et CSRF** : cookie de session Flask `HttpOnly` (plus `Secure` et `SameSite=Lax` avec `ENFORCE_HTTPS=true`) ; chaque requête qui modifie quelque chose (connexion, import, actualisation, envoi Slack) porte l'en-tête `X-CSRF-Token`, comparé au jeton gardé en session (copie lisible dans le cookie `csrf_token`, `SameSite=Strict`).
* **Imports** : seuls des `.csv` sont acceptés, leurs colonnes sont vérifiées avant de remplacer une source ; un fichier refusé laisse la source précédente intacte.
* **Messages d'erreur génériques** : les détails d'erreurs (traceback, chemins) ne sont jamais renvoyés au navigateur ; ils sont écrits dans `logs/app.log` (`make logs`). L'API répond `{"error": {"code", "message"}}` avec un message en français ; l'interface l'affiche avec une action pour réessayer, et un état dédié (et non une erreur) lorsqu'aucune donnée n'a encore été importée.
* **Journal d'audit** : `logs/audit.log` trace les actions sensibles (connexions, actualisations de données, envois Slack, actions reeval) avec l'IP cliente — jamais les identifiants.

---

## Démarrage Rapide

### Option A: Avec Docker (Recommandé)

1. **Construire et lancer le conteneur :**

   ```bash
   make up          # équivaut à : docker compose up -d --build
   ```

2. **Accéder à l'application :**
   Rendez-vous sur [http://localhost:80](http://localhost:80)

**Commandes disponibles :**

| Commande     | Effet                                                          |
| ------------ | -------------------------------------------------------------- |
| `make up`    | Construit l'image (frontend compris) et démarre les conteneurs  |
| `make logs`  | Suit les journaux (tracebacks, actualisations, scheduler)       |
| `make down`  | Arrête les conteneurs                                           |
| `make visits`| Classement des pages vues (`DAYS=30 TOP=20` en option)          |
| `make clean` | Purge images, volumes et cache Docker inutilisés                |

### Option B: Sans Docker (Développement local)

**1. Installation**

```bash
# Créer un venv
python -m venv .venv
# Activer le venv
# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

**2. Configuration**

Renommez `.env.example` en `.env` (si disponible) et configurez vos variables :
```
SLACK_TOKEN=xoxb-...
SLACK_CHANNEL=...
```

**3. Lancement**

```bash
# Interface : Node 22 ou plus récent
cd frontend
npm ci
npm run build        # écrit frontend/build, servi par Flask
cd ..

python run.py
```
L'application sera accessible sur http://127.0.0.1:5000

**Développement de l'interface** : avec `python run.py` lancé, `cd frontend && npm run dev` ouvre http://localhost:5173 avec rechargement à chaud ; Vite relaie `/api` et `/reeval` vers Flask.

**Tests**

```bash
python -m pytest -q tests              # Python, API comprise
cd frontend
npm run check                          # types et avertissements Svelte
npm run build && npm run test:e2e      # parcours Playwright + axe (WCAG 2.2 AA), Chrome requis
```

Les tests de bout en bout lancent `tests/e2e_server.py` : l'application réelle avec des données fictives, une connexion Nexus simulée et aucun envoi Slack.

---

## Déploiement sur EC2

Documentation complète disponible dans [DEPLOYMENT.md](DEPLOYMENT.md).

En résumé :
1. Clonez le repo sur l'instance.
2. Créez votre fichier `.env`.
3. Lancez avec `docker compose up -d --build`.

---

## Structure du projet

```
slack_bot_flask/
├─ app/
│  ├─ __init__.py                   # create_app, logging, pages d'erreur, scheduler
│  ├─ api.py                        # API JSON /api/v1 (lecture, connexion, import, Slack)
│  ├─ spa.py                        # sert l'interface compilée (frontend/build)
│  ├─ routes.py                     # authentification globale, anciennes URL redirigées
│  ├─ extensions.py                 # rate limiter partagé
│  ├─ slack_handler.py              # fonctions post_message et post_thread_message
│  └─ static/favicon.svg            # utilisé par /reeval
├─ frontend/                        # interface SvelteKit (Svelte 5, TypeScript, Vite)
│  ├─ src/routes/                   # une page par écran
│  ├─ src/lib/                      # composants, graphiques, styles, thème saisonnier
│  └─ e2e/                          # tests Playwright et axe
├─ backend/
│  ├─ audit.py                      # journal des actions sensibles
│  ├─ crypto_utils.py               # chiffrement des identifiants au repos
│  ├─ nexus_client.py               # client API Nexus & téléchargement des exports
│  ├─ kpi_animators.py              # fonctions de traitement en logique animateurs
│  ├─ kpi_comments.py               # logique commentaires
│  ├─ kpi_masterclass.py            # logique masterclass
│  ├─ kpi_techaway.py               # logique techaway
│  ├─ preprocess.py                 # preprocess et light_preprocess
│  ├─ reporting.py                  # formattage des messages pour Slack
│  ├─ scheduler.py                  # job du récap hebdomadaire
│  ├─ job_state.py                  # verrous inter-workers & suivi du récap hebdo
│  ├─ utils.py                      # fonctions utilitaires
│  └─ mapping/
├─ data/
│  ├─ processed/
│  └─ uploads/
├─ reevaluation_time_exercise/      # module de reevaluation du temps des exercices
│  ├─ app/
│  │  ├─ static/
│  │  ├─ templates/
│  │  ├─ data_processor.py          # logique de traitement des modules et cohortes
│  │  ├─ nexus_client.py            # client API Nexus
│  │  └─ routes.py                  # endpoints reeval (login, dashboard, APIs)
├─ deploy/                          # configurations nginx (HTTP et HTTPS)
├─ config.py                        # variables d'env (bot slack et app)
├─ DESIGN.md                        # système visuel : jetons, composants, règles
├─ Makefile                         # up / logs / down / visits / clean
├─ Dockerfile
├─ docker-compose.yml
├─ DEPLOYMENT.md
└─ run.py
```

---

## Données

L'application lit les exports bruts déposés dans `data/uploads/` sous des noms standardisés :

| Fichier                             | Sondage Nexus                  |
| ----------------------------------- | ------------------------------ |
| `post_meeting_masterclass.csv`      | Masterclass (FR)               |
| `post_meeting_masterclass_en.csv`   | Masterclass (EN)               |
| `techaway_post_tp.csv`              | TechAway post-TP (FR)          |
| `techaway_post_tp_en.csv`           | TechAway post-TP (EN)          |

Le bouton **Actualiser** et la page **Importer des fichiers** (`/importer`) écrivent tous deux sous ces noms, puis
retraitent **l'ensemble** des sources vers `data/processed/merged_processed.csv`, le
fichier unique consommé par les vues. Importer un seul sondage ne supprime donc pas
les données de l'autre.

