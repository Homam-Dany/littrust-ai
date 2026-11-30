# Audit des datasets

| Jeu | Provenance et droits | Données mesurées | Pertinence et manques |
| --- | --- | --- | --- |
| `data/samples/demo-catalog.csv` | Notices rédigées pour le projet. Lien Gutenberg dans chaque ligne, livres signalés dans le domaine public aux États-Unis. Vérifier les droits territoriaux des textes avant toute republication. | 7 notices, 3 en français et 4 en anglais, 5 genres. Champs title, author, genre, language, year, description, url. Années d’édition, sans période ni population d’enquête. | Catalogue uniquement. Absence du canal, de l’âge, de la confiance et des quatre dimensions. [Politique Gutenberg](https://www.gutenberg.org/policy/license.html) |
| `data/samples/lab-pilot.csv` | Douze exemples synthétiques du cahier d’audit, enrichis de métadonnées de test. Source locale. | 12 FR, dont 6 tranches 18–25 fictives, 1 autre tranche, 5 inconnues. Goodreads renseigné pour 1 cas. Date fictive 2026-10-01. Les 12 valeurs de confiance déclarée et les 48 évaluations de dimensions sont manquantes. | Tests des cas limites et du pipeline. Aucune observation humaine ni échantillonnage. |
| `apps/backend/tests/data/lab_expected.json` | Enveloppe des douze énoncés, étiquettes attendues codées pour vérifier le cahier des charges. | 12 structures avec sources, facteurs, confiance et sentiment attendu. | Référence logicielle utilisée dans la conception des règles. Aucun benchmark indépendant. |
| Corpus de l’établissement | À constituer par questionnaire pilote ou import de commentaires autorisés. | Aucune observation fournie pour cet audit. | Besoin en âges déclarés, épisodes de découverte, dimensions, cible indépendante et manuel de codage. |

## Sources candidates

- **UCSD Book Graph**. Ensemble recueilli fin 2017. Les auteurs restreignent l’usage au cadre académique et demandent de ne pas redistribuer les données. Les avis et notes servent éventuellement à un rapprochement méthodologique. L’étiquette de genre Young Adult ne confirme aucun âge des auteurs d’avis. Le corpus n’a pas été téléchargé. [Conditions et fichiers UCSD](https://mcauleylab.ucsd.edu/public_datasets/gdrive/goodreads/UCSD%20Book%20Graph.html)
- **Amazon Reviews’23**. La documentation décrit notes, avis, métadonnées et horodatage. Les champs décrits ne renseignent pas la confiance envers une recommandation précise. Les droits et le périmètre d’une éventuelle utilisation demandent examen. [Schéma de la source](https://amazon-reviews-2023.github.io/index.html)
- **Open Library et Google Books**. Candidats à la normalisation des ouvrages. Leur catalogue ne remplace pas un instrument de mesure de confiance. [Guide Open Library](https://openlibrary.org/developers/api) · [Métadonnées Google Books](https://developers.google.com/books/docs/v1/reference/volumes)

Le mode démo accepte les lots synthétiques, et le mode recherche exige un type réel déclaré, une provenance et une référence de droits. Les volumes et le mode d’une base sont distincts. La plateforme contrôle ces déclarations, la vérification documentaire de leur exactitude est institutionnelle.
