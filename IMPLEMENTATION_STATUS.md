# État d’implémentation

Audit du 30 novembre 2026. L’état d’origine est sauvegardé par le tag local `audit-avant-ae80316`. Les résultats de ce jalon portent sur le logiciel et le pilote fictif.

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
| GitHub Actions | Implémentée | Quatre jobs réussis sur la référence ae80316. La version auditée a été rejouée localement. |
| Laboratoire de recherche | Testée | Aperçu de trois analyses fictives dès l’accueil en mode démo, puis études privées, import CSV/JSON et questionnaire pour les chercheurs |
| Annotation, indices lexicaux et sorties | Testée | Douze cas textuels, extraits, révisions, agrégats et exports CSV/JSON |
| Études guidées et collecte en ligne | Testée | Modèle d’étude, plan d’analyse, protocole figé, version dédiée, liens individuels et clôture |
| Double annotation privée | Testée | Second codage indépendant, accès spécifique à l’étude, accord par facteur et revue des écarts |
| Rapport PDF et dossier ZIP | Testée | Graphiques descriptifs et dossier avec agrégats, dictionnaire, instrument et manifeste |
| Connecteurs, Excel/Parquet et éditions avancées d’instrument | À faire | Validation institutionnelle et prochain jalon |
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
- Gitleaks 8.30.0, exécuté hors réseau sur une copie filtrée des sources du jalon initial, n’a détecté aucun secret.
- Pour les études guidées, la collecte, le partage et les exports, **37 tests Python passent avec 91,09 % de couverture**. Le test de soumission concurrente d’un même lien conserve une seule réponse. Le scénario Chromium sur PostgreSQL vérifie l’aperçu, le formulaire sans compte en format mobile, la clôture, les deux annotations et le téléchargement des deux rapports. Le premier essai du scénario a révélé un sélecteur trop strict pour le menu de canaux. Le scénario passe avec sa recherche par rôle accessible. La migration 0003 a été appliquée sur une base PostgreSQL de démonstration déjà utilisée, après sauvegarde et vérification de ses effectifs.
- Après l’audit, 33 tests Python réussis et 89,73 % de couverture. Le parcours chercheur passe dans Chromium sur PostgreSQL et la sauvegarde est restaurable. La mise à jour de l’accueil porte la suite à **34 tests réussis, 89,73 % de couverture**. Chromium vérifie l’aperçu public, l’accès administrateur et les parcours privés sur ordinateur et mobile. [Résultats complets](reports/audit/RESULTATS_TESTS.md) · [Dossier professeur](research_handover/01_PRESENTATION_DU_PROJET.md)
