# État d’implémentation

Livraison du 30 novembre 2026, version de démonstration 0.1.0.

| Fonction | État | Vérification |
| --- | --- | --- |
| Architecture, protocole et modèle de menace | Implémentée | Documents versionnables et décisions de reprise |
| Docker, migration Alembic, Nginx et PostgreSQL | Testée | Construction, démarrage, états de santé et sauvegarde/restauration |
| Catalogue et fiches avec provenance | Testée | Sept notices, recherche sans distinction d’accents, filtres et pagination |
| Comptes, sessions et permissions | Testée | Connexion, validation visible des champs, inscription lecteur, redirections par rôle, Argon2id et révocation |
| Espace administrateur | Testée | Statistiques, recherche, pagination, contrôle serveur des accès et modification des rôles lecteur et chercheur |
| Import CSV bibliographique | Testée | Rejet atomique, idempotence, doublons, taille, rapport et concurrence |
| Préférences et suggestions par genre | Testée | Parcours navigateur avec justification du genre |
| Vue descriptive du catalogue et thème | Testée | Données PostgreSQL, bascule du thème et Chromium mobile |
| Notebooks bibliographiques et poster A1 | Testée | Trois exécutions Jupyter. PDF A1 d’une page et texte extractible |
| Source LaTeX, bibliographie et guides | Implémentée | Moteur LaTeX indisponible localement |
| GitHub Actions | Implémentée | Les premières exécutions hébergées ont validé frontend et secrets. Les jobs backend et compose ciblent Ubuntu 24.04 pour la version Python 3.14.3 verrouillée |
| Connecteurs, formats additionnels, questionnaires, annotation et exports | À faire | Prochaine étape de phase 2 |
| Corpus scientifique original | Bloquée | Protocole validé, autorisations et collecte requis |
| NLP entraîné, LTS, hybride, graphes, RAG et MLOps | À faire | Dépendent du corpus, des évaluations et des ressources de calcul |
| Validation scientifique | À faire | Aucun modèle entraîné ni aucun résultat expérimental sur la confiance |
| Production | À faire | HTTPS, exploitation, contrôle de sécurité et validation institutionnelle |

## Journal de vérification

- Construction Angular et TypeScript réussie avec Angular 21.2.26. La compilation des feuilles de style et les contrôles stricts des gabarits font partie du build.
- Ruff et la suite d’intégration passent. **15 tests, 86,16 % de couverture** du code Python mesuré. Starlette signale la dépréciation de son adaptateur de test HTTPX.
- Le premier import a révélé un flush prématuré avant l’affectation du rapport. L’ordre des opérations a été corrigé et le premier jeu de notices a ensuite été chargé sur PostgreSQL.
- Les scripts PowerShell et Bash via Git for Windows ont été exécutés. La relance conserve les sept notices. L’exécution Bash sous WSL ou Linux hors conteneurs reste à vérifier.
- Le parcours Chromium sur une pile PostgreSQL séparée couvre la connexion par rôle, l’inscription, l’espace lecteur, la révocation après changement de rôle, l’import et le parcours mobile. Il vérifie l’accès administrateur après rechargement et le refus d’accès au lecteur.
- L’audit Python OSV ne signale aucun avis connu dans les dépendances verrouillées. L’avis élevé sur Angular Router a été corrigé par mise à jour. npm recense 16 entrées modérées liées aux outils de construction. Docker Scout requiert une connexion Docker Hub pour l’analyse d’images.
- Gitleaks 8.30.0, exécuté hors réseau sur une copie filtrée des sources, n’a détecté aucun secret.
