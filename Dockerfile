# --- Étape 1 : build du frontend SvelteKit (Node, absent de l'image finale) ---
FROM node:22-alpine AS frontend

WORKDIR /frontend

# Dépendances d'abord : une modification du code ne réinstalle pas npm
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/ ./
RUN npm run build


# --- Étape 2 : image d'exécution, Python seul ---
FROM python:3.11-slim

WORKDIR /app

# PYTHONUNBUFFERED : sans ça, la sortie est bufferisée hors terminal et les
# journaux n'apparaissent qu'avec du retard dans `make logs`.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Dépendances d'abord, code ensuite : une modification du code ne réinvalide
# pas la couche d'installation pip.
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Code Python (node_modules et builds locaux exclus par .dockerignore)
COPY . /app

# Fichiers statiques de l'interface, servis par Flask (app/spa.py)
COPY --from=frontend /frontend/build /app/frontend/build

EXPOSE 5000

ENV FLASK_APP=run.py

# gthread workers allow concurrent request handling while background threads process data
CMD ["gunicorn", "--timeout", "600", "--worker-class", "gthread", "--workers", "2", "--threads", "4", "--bind", "0.0.0.0:5000", "run:app"]
