# Feuille de route

| Phase | Livrable | Jalon |
| --- | --- | --- |
| 0 | Architecture, environnement CPU, migrations, Compose, CI, modèle de menace | Construction et démarrage local |
| 1 | Catalogue, comptes, sessions révocables, préférences et interface | Flux navigateur–API–base |
| 2 | Import bibliographique transactionnel, rapport de qualité, provenance | Rejouabilité et absence de chargement partiel |
| 2 suite | Corpus, consentement, questionnaires, annotations et exports | Validation institutionnelle et essais avec corpus autorisé |
| 3–4 | Baselines NLP et LTS, comparaison et calibration | Évaluation par partitions groupées et temporelles |
| 5–6 | Recommandation hybride, ablations, observatoire et graphes | Comparaison à baselines et contrôle des effectifs |
| 7–8 | RAG ancré, supervision, audit, rapport et passation | Validation scientifique et technique avant mise en production |

La première livraison vise les phases 0, 1 et le premier flux de phase 2. Le classement à froid utilise la correspondance explicite avec les préférences de genre. Aucun corpus de participants n’est inclus.

## Environnement observé

Windows, PowerShell, Python 3.14.3, Node.js 24.14.1, npm 11.12.1 et Docker Desktop avec moteur Linux. Huit processeurs logiques, environ 16 Gio de RAM, Intel UHD 620 et environ 33 Gio libres sur C:. Le socle fonctionne sur CPU. La disponibilité des bibliothèques de Deep Learning devra être vérifiée dans un environnement expérimental dédié.
