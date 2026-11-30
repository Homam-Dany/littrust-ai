# LitTrust AI

Observatoire intelligent de la recommandation littéraire. Master Ingénierie des Données et Intelligence Artificielle, Faculté des Sciences et Techniques de Tanger, 2026–2027. Homam Dany et Houssam El Hajioui, sous l’encadrement de Pr. Sanae Dahman.

Le laboratoire privé permet de créer des études sur les sources de découverte et la confiance. Il permet de figer un protocole, de recueillir des réponses par lien individuel, d’importer un CSV/JSON, de comparer deux annotations et d’exporter un dossier PDF/ZIP. Les indices lexicaux français signalent des extraits vérifiables. Le catalogue bibliographique et les suggestions par genre restent disponibles. Les [données de démonstration](data/samples/README.md) séparent notices et commentaires fictifs.

**Pour le professeur** [Dossier de reprise](research_handover/01_PRESENTATION_DU_PROJET.md) · [Première étude pilote](research_handover/04_GUIDE_PRISE_EN_MAIN_CHERCHEUR.md) · [Rapport final d’audit](reports/audit/RAPPORT_FINAL_AUDIT.md).

## Démarrer en local

Docker Desktop ou Docker Engine avec Compose v2. Le premier démarrage télécharge les images et génère le mot de passe de PostgreSQL dans le fichier local .env.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -LoadDemo
```

```bash
bash scripts/start.sh --load-demo
```

Ouvrir [LitTrust AI](http://127.0.0.1:8080/). En démonstration, la page d’accueil et l’onglet **Laboratoire** proposent des exemples analysés sans compte chercheur. Pour accéder aux études privées, l’administrateur peut attribuer le rôle **Chercheur** au compte choisi.

Le [point de contrôle de disponibilité](http://127.0.0.1:8080/api/v1/health/ready) permet de vérifier le démarrage. Dans l’interface, choisissez **Connexion** ou **Créer un compte**. L’inscription ouvre l’espace lecteur. Les comptes chercheur et administrateur se créent depuis la machine qui héberge Compose. La CLI invite à saisir le mot de passe.

```text
docker compose exec api python -m littrust.cli add-account chercheur@example.org --role researcher
```

## Documentation

- [Architecture](ARCHITECTURE.md), [plan](PROJECT_PLAN.md), [état d’implémentation](IMPLEMENTATION_STATUS.md) et [protocole](RESEARCH_PROTOCOL.md).
- [Installation](docs/GUIDE_INSTALLATION.md), [administration](docs/GUIDE_ADMINISTRATEUR.md), [dépannage](docs/TROUBLESHOOTING.md) et [reprise](docs/HANDOVER.md).
- [Guide utilisateur](docs/GUIDE_UTILISATEUR.md), [guide chercheur](docs/GUIDE_CHERCHEUR.md) et [guide développeur](docs/GUIDE_DEVELOPPEUR.md).
- [API](docs/API_REFERENCE.md), [dictionnaire](docs/DATA_DICTIONARY.md), [sécurité](SECURITY.md), [modèle de menace](THREAT_MODEL.md), [limites](docs/KNOWN_LIMITATIONS.md).

- [Rapport de livraison](reports/LIVRAISON.md), [rapport LaTeX et poster A1](reports/README.md), [notebooks](notebooks/README.md).

La collecte d’un corpus humain autorisé, l’évaluation indépendante, l’entraînement et le déploiement de production figurent dans le [plan d’audit](reports/audit/PLAN_CORRECTION.md).
