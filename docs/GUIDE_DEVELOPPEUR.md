# Guide développeur

## Backend au premier plan

Avec Python 3.14 et uv 0.13.7, depuis `apps/backend` :

```text
uv sync --locked --no-install-project
uv run --locked alembic upgrade head
uv run --locked python -m littrust.cli load-demo ../../data/samples/demo-catalog.csv
uv run --locked uvicorn littrust.main:create_app --factory --host 127.0.0.1 --no-access-log
```

Le fichier SQLite est créé sous le répertoire courant. Configurer LITTRUST_DATABASE_URL pour changer de base.

## Frontend et vérifications

Depuis `apps/frontend`, lancer `npm ci` et `npm start`. Le proxy de développement redirige /api vers le port 8000. Les styles SCSS partagent des variables et des composants. Angular et TypeScript sont validés par `npm run typecheck` puis `npm run build`.

Depuis `apps/backend`, lancer `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, `uv run --locked python -m pytest --cov=littrust` et `uv audit --locked`. Exécuter `npm audit --audit-level=high` depuis `apps/frontend`.

## Essai navigateur

Installer Playwright 1.58.0 et Chromium via `python -m playwright install chromium`. Depuis la racine, démarrer une instance d’essai avec LITTRUST_PORT=18080 et `docker compose -p littrust-e2e up -d --build --wait`. Charger le catalogue avec `docker compose -p littrust-e2e exec -T api python -m littrust.cli load-demo data/samples/demo-catalog.csv`, puis lancer `python tests/e2e/smoke.py`. Ce scénario crée des comptes et des notices fictifs dans l’instance d’essai. Arrêter ensuite avec `docker compose -p littrust-e2e stop`.
