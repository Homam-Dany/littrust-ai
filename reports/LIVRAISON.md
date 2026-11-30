# Rapport de livraison intermédiaire

**Date** 30 novembre 2026. **Version** 0.1.0. **Cible vérifiée** Docker Desktop sous Windows, services Linux et navigateur Chromium.

## Résultat livré

L’instance locale écoute sur le port 8080. Le parcours chercheur suit le chargement d’un CSV jusqu’à la publication dans PostgreSQL et l’affichage Angular. Un lecteur choisit les genres qui conditionnent ses suggestions. Le premier compte administrateur se crée via la CLI. L’espace web d’administration affiche les comptes, permet de les filtrer et gère les rôles lecteur et chercheur. Les modes démo et recherche ont chacun leur stockage, avec un contrôle du mode au démarrage.

## Arborescence

| Emplacement | Contenu |
| --- | --- |
| apps/backend | FastAPI, SQLAlchemy, Alembic, CLI et tests |
| apps/frontend | Angular strict, RxJS, SCSS, styles et illustration d’accueil |
| infrastructure, scripts et docker-compose.yml | Nginx, lancement et conteneurs |
| data/samples | Notices publiques de démonstration et provenance |
| notebooks et reports | Explorations exécutées, rapport LaTeX, bibliographie et poster A1 |
| docs et fichiers racine | Protocole, sécurité, contrats API, scénarios et reprise |

## Données et preuves

- Catalogue de sept œuvres, sept auteurs, deux langues et cinq genres. Les fiches pointent vers des éditions de Project Gutenberg signalées comme relevant du domaine public aux États-Unis. Les genres et résumés sont éditoriaux. L’illustration d’accueil a été générée pour le projet.
- Les seules données supplémentaires utilisées sont des fixtures de test sur des bases distinctes. Aucun corpus de participants, entraînement ni résultat scientifique n’est inclus.
- La suite Python comprend 15 tests pour 86,16 % de couverture. Le parcours Chromium est passé sur ordinateur et mobile avec PostgreSQL, de l’inscription lecteur au changement de rôle par un administrateur. Trois notebooks se sont exécutés, et la sauvegarde a restitué les sept notices dans une base cible distincte.
- OSV n’a rapporté aucun avis connu dans l’environnement Python verrouillé. npm ne signale plus d’avis élevé après la mise à jour Angular et recense 16 entrées modérées dans l’outillage de construction. L’analyse d’images Docker Scout s’est arrêtée à l’exigence de connexion Docker Hub. Gitleaks 8.30.0 n’a détecté aucun secret dans la copie filtrée des fichiers destinés au dépôt. Les images restent à analyser.
- Le PDF du poster A1 est vérifié. La source LaTeX et les références sont livrées, avec compilation à vérifier sur un environnement TeX. Le workflow GitHub Actions est écrit et son exécution hébergée reste à vérifier.

## Reprise et suite scientifique

Voir [le lancement](../README.md), [les prérequis matériels](../PROJECT_PLAN.md), [le guide de reprise](../docs/HANDOVER.md) et [le registre détaillé](../IMPLEMENTATION_STATUS.md). La collecte et l’annotation du corpus sont les prérequis des modèles NLP, du score LTS et des évaluations de la recommandation hybride.
