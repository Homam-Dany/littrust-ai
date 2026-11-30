# Guide d’installation

## Installation avec Docker Compose

Utiliser un moteur Docker configuré pour les conteneurs Linux. Le script crée .env avec un secret aléatoire lors du premier lancement. L’adresse de l’application est http://127.0.0.1:8080. Le port peut être choisi par LITTRUST_PORT dans .env. Le build prend plus de temps au premier téléchargement des images.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -LoadDemo
```

```bash
bash scripts/start.sh --load-demo
```

L’API exécute `alembic upgrade head` au démarrage. Compose attend que PostgreSQL, l’API et Nginx soient disponibles. Les notices de démonstration se chargent une seule fois par contenu et provenance. Lancer sans l’option de chargement pour démarrer avec une base vide.

```text
docker compose ps
docker compose exec api python -m littrust.cli add-account chercheur@example.org --role researcher
docker compose exec api python -m littrust.cli add-account admin@example.org --role admin
docker compose stop
```

La déconnexion, l’arrêt et le redémarrage sont indépendants. Les données sont conservées dans le volume Compose du mode choisi. La commande de création d’un compte administrateur demande son mot de passe dans le terminal. Connectez-vous ensuite dans l’interface pour ouvrir **Administration**. La réinitialisation des mots de passe reste à développer.

## Instance de recherche

Utiliser `LITTRUST_MODE=research` dans la configuration d’une instance distincte et choisir un autre port si la démonstration tourne en parallèle. Compose utilise un nom de projet et un volume propres à chaque mode. Une base initialisée dans un mode sera refusée dans l’autre. Commencer par des métadonnées bibliographiques autorisées. La collecte de participants requiert la validation du protocole et le module prévu à cet effet.
