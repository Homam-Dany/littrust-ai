# LitTrust AI

Observatoire intelligent de la recommandation littéraire. Master Ingénierie des Données et Intelligence Artificielle, Faculté des Sciences et Techniques de Tanger, 2026–2027. Homam Dany et Houssam El Hajioui, sous l’encadrement de Pr. Sanae Dahman.

Le premier incrément relie Angular, FastAPI et PostgreSQL. Il couvre le catalogue, les comptes lecteur, les préférences, les suggestions par correspondance de genre et l’import bibliographique réservé au chercheur. Les indicateurs de l’accueil proviennent du catalogue. Les sept notices de démonstration sont documentées dans [data/samples](data/samples/README.md).

## Démarrer en local

Docker Desktop ou Docker Engine avec Compose v2. Le premier démarrage télécharge les images et génère le mot de passe de PostgreSQL dans le fichier local .env.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -LoadDemo
```

```bash
bash scripts/start.sh --load-demo
```

Ouvrir [LitTrust AI](http://127.0.0.1:8080/) et vérifier la [disponibilité](http://127.0.0.1:8080/api/v1/health/ready). Dans l’interface, choisissez **Connexion** ou **Créer un compte**. L’inscription ouvre l’espace lecteur. Les comptes chercheur et administrateur se créent depuis la machine qui héberge Compose. La CLI invite à saisir le mot de passe.

```text
docker compose exec api python -m littrust.cli add-account chercheur@example.org --role researcher
```

## Documentation

- [Architecture](ARCHITECTURE.md), [plan](PROJECT_PLAN.md), [état d’implémentation](IMPLEMENTATION_STATUS.md) et [protocole](RESEARCH_PROTOCOL.md).
- [Installation](docs/GUIDE_INSTALLATION.md), [administration](docs/GUIDE_ADMINISTRATEUR.md), [dépannage](docs/TROUBLESHOOTING.md) et [reprise](docs/HANDOVER.md).
- [Guide utilisateur](docs/GUIDE_UTILISATEUR.md), [guide chercheur](docs/GUIDE_CHERCHEUR.md) et [guide développeur](docs/GUIDE_DEVELOPPEUR.md).
- [API](docs/API_REFERENCE.md), [dictionnaire](docs/DATA_DICTIONARY.md), [sécurité](SECURITY.md), [modèle de menace](THREAT_MODEL.md), [limites](docs/KNOWN_LIMITATIONS.md).

- [Rapport de livraison](reports/LIVRAISON.md), [rapport LaTeX et poster A1](reports/README.md), [notebooks](notebooks/README.md).

Le corpus d’avis annotés, l’entraînement des modèles, l’évaluation scientifique et le déploiement de production figurent dans la feuille de route.
