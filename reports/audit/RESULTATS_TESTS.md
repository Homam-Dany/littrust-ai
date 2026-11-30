# Résultats des vérifications

**Date** 30 novembre 2026 UTC. Windows avec Python 3.14.3, Node 24, Docker Desktop et Chromium. Base de test séparée, corpus fictif.

| Commande ou scénario | Résultat effectué |
| --- | --- |
| `uv run --locked python -m pytest --cov=littrust --cov-fail-under=80 --tb=short -q` au départ | 15 réussites, couverture de 85,76 %. |
| `uv run --locked ruff check .` et `uv run --locked ruff format --check .` | Réussite après formatage. |
| Même suite pytest après correction | 34 réussites, couverture de 89,73 %. 19 cas ajoutés, dont le contrôle des épisodes distincts à texte identique et l’aperçu public limité au mode démo. |
| `npm run typecheck` et `npm run build` | TypeScript et compilation Angular réussis. La compilation Docker du laboratoire avec les versions de résultats est également passée. |
| `docker compose -p littrust-e2e up -d --build --wait`, chargement du catalogue et `python tests/e2e/smoke.py` | Parcours Chromium chercheur de bout en bout sur PostgreSQL, ainsi que les parcours hérités. Le scénario vérifie l’aperçu dès l’accueil, le lien pour gérer les accès depuis le laboratoire et le chargement sans cache du document HTML. L’accueil et l’inscription sont vérifiés sur un écran mobile. |
| Sauvegarde `pg_dump -Fc` puis `pg_restore --exit-on-error` dans une autre base de test | Au premier essai de restauration après migration, les quatre comptes source/cible correspondent. 12 notices bibliographiques présentes après plusieurs essais, 1 étude, 12 observations, 1 révision. |
| Sauvegarde locale avant migration et `docker compose up -d --build --wait` | Sauvegarde créée dans le conteneur DB en accès restreint. La base de démo existante est à la révision 0002 et conserve ses 7 notices. API prête sur le port 8080. |
| `uv audit --locked` | Aucun avis connu dans les 39 paquets contrôlés par OSV. |
| `npm audit --audit-level=high` | Seuil élevé satisfait. 16 entrées modérées liées à des dépendances de construction. |
| Gitleaks 8.30.0 hors réseau et `git check-ignore` | Aucun secret signalé dans la copie des sources. `.env`, sauvegardes et corpus hors exemples autorisés exclus. |
| Trois notebooks 01–03 avec NotebookClient et nbformat | Exécution réussie. Avertissement asyncio/Tornado sous Windows. Ils calculent uniquement des résultats bibliographiques. |
| Docker Scout sur l’image backend | Analyse bloquée par la demande d’authentification Docker Hub. |
| Mesure locale du moteur seul | 7 essais de 1 000 textes courts fictifs répétés, médiane 157,4 ms, min 118,2 ms, max 246,4 ms. Pas d’accès HTTP/DB ni de charge simultanée dans cette mesure. |

## Cas textuels obligatoires

| Cas | Test | Comportement observé |
| --- | --- | --- |
| 1 | Enseignant et expertise positive | Enseignant, expertise positive, confiance indéterminée |
| 2 | Amie et proximité de goûts | Amitié, affinité positive |
| 3 | Viralité sur BookTok | BookTok, popularité, confiance indéterminée |
| 4 | Influenceuse parlant des défauts | Influence littéraire, authenticité positive, confiance positive |
| 5 | Expertise et goûts communs | Expertise et affinité positives, source indéterminée |
| 6 | Méfiance envers la popularité | Popularité négative et confiance exprimée négative |
| 7 | Malgré son expertise | Expertise à polarité incertaine, confiance négative |
| 8 | 250 pages | Aucun facteur, confiance indéterminée |
| 9 | Livre apprécié, recommandant décrié | Sentiment envers le livre positif, confiance négative |
| 10 | Goodreads et bibliothèque | Plateforme préservée et source bibliothèque |
| 11 | Ami puis BookTube | Deux sources dans l’ordre du texte |
| 12 | On m’a conseillé | Source et confiance indéterminées |

Les tests vérifient aussi les offsets des extraits, une source niée, des expressions de confiance contradictoires et l’abstention pour en/ar/ary/langue inconnue. La réussite porte sur les exemples définis par le cahier des charges. Une performance de généralisation exige une évaluation distincte.

## Sécurité et limites d’essai

Les essais API couvrent refus de rôle, étude étrangère, export privé non confirmé, en-tête d’écriture manquant, taille de fichier, refus de consentement, mode incohérent et rejet d’un identifiant direct. Les preuves textuelles inexactes et les révisions obsolètes sont rejetées. Le test de déduplication conserve trois mesures distinctes à partir de quatre lignes au texte identique, dont une copie exacte.

Starlette signale une dépréciation de son adaptateur HTTPX. Une fermeture explicite des connexions de fixture a supprimé l’avertissement de ressource constaté pendant la première exécution après intégration. Les invites de mot de passe en entrée redirigée concernent des identifiants générés pour les tests. L’analyse des images système, un test de charge concurrente et la validation scientifique sur corpus indépendant restent ouverts. La CI GitHub verte du commit `ae80316` concerne la référence antérieure.
