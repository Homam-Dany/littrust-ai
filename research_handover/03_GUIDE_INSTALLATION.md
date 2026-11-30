# Installation

Prérequis de l’instance pilote. Docker Desktop ou Docker Engine avec Compose, un port local disponible, des conteneurs Linux.

Depuis le dossier du projet, avec PowerShell :

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -LoadDemo
docker compose exec api python -m littrust.cli add-account chercheur@example.org --role researcher
```

Avec Bash, remplacer la première commande par `bash scripts/start.sh --load-demo`. Remplacer l’adresse du compte par celle du chercheur. Le terminal demande deux fois un mot de passe de 12 à 128 caractères. La CLI affiche l’adresse utilisée.

Ouvrir l’instance locale sur le port 8080 puis **Connexion**. Le rôle chercheur donne accès au laboratoire. L’installation de démonstration permet de reproduire un essai fictif. Le mode recherche emploie un autre projet et volume Compose. Faire valider l’infrastructure et les autorisations avant de le configurer avec des données réelles. [Installation détaillée](../docs/GUIDE_INSTALLATION.md)
