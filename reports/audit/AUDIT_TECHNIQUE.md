# Audit technique

## Avant correction

Le commit `ae80316a60fa9e7dc92c14fd44071cb7eda896c6` démarrait sous Docker, nginx et FastAPI avec PostgreSQL. L’inspection des migrations et de la base active a retrouvé `accounts`, `web_sessions`, `installation`, `books` et `dataset_imports`, plus la table Alembic. Les routes bibliographiques, profils et rôles sont dans `accounts_api.py`, `admin_api.py` et `catalog_api.py`. La recherche de modèles, paramètres et artefacts suivis dans Git n’a retrouvé aucun entraînement. Les notebooks 01–03 décrivent le catalogue.

## Après correction

- Migration additive `0002_research_lab`. Les nouvelles tables stockent études, lots, observations et révisions. Alembic importe la métadonnée des modèles du lab pour les comparaisons de schéma.
- `lab_api.py` applique le rôle chercheur puis l’appartenance de chaque étude. `lab_ingestion.py` contrôle les fichiers et conserve les rapports de rejet. `lab_nlp.py` restitue une version et des extraits. `lab_metrics.py` isole les calculs des routes.
- Angular place le laboratoire à l’entrée chercheur. Les annotations humaines sont éditées à côté du commentaire. L’affichage des indices automatiques est replié lors d’une première annotation.
- La limite est de 512 Kio par import et 1 000 observations par étude. L’analyse est synchrone dans le pilote. Les écritures d’une étude sont sérialisées et les corrections concurrentes sont signalées par un conflit de révision.
- Les requêtes d’observations et de synthèse lisent au plus 1 000 lignes. Le périmètre actuel permet une étude pilote limitée. La pagination de tous les projets, l’analyse asynchrone, les tests de charge concurrente et la gestion d’une rétention volumineuse constituent les travaux d’échelle.
- Les dépendances n’ont pas nécessité de nouveau paquet d’exécution pour le laboratoire. Les builds existants et les vérifications de sécurité continuent de s’appliquer. Les modèles statistique et profond restent hors de l’API actuelle.

## Reproductibilité technique

Le tag local permet de reconstruire le code avant correction sans réinitialiser le dossier courant. Les conteneurs PostgreSQL de démonstration et de test ont des volumes distincts. Les essais de migration, de sauvegarde et de restauration sont consignés dans [les résultats](RESULTATS_TESTS.md). Les fichiers volumineux, caches et données privées restent exclus des artefacts livrés.
