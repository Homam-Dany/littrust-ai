# Audit scientifique

## Référence

**Sujet** Observatoire IA de la recommandation littéraire chez les jeunes lecteurs. Cartographie des sources de découverte et mesure de la confiance par le traitement automatique du langage.

**Problématique** Dans quelle mesure la collecte, la structuration et l’analyse d’avis et de commentaires en ligne permettent-elles d’identifier les sources de découverte et d’étudier l’expertise, l’affinité, la popularité et l’authenticité qui fondent la confiance dans les recommandations ?

Le tag local `audit-avant-ae80316` désigne le commit initial de comparaison. Les cinq tables applicatives du schéma initial portent sur les comptes, sessions, notices, rapports d’import et mode d’installation. Le CSV public décrit des ouvrages. La route de suggestion sélectionne les genres choisis et trie les titres. Ce dispositif ne contient aucune unité d’observation lecteur–recommandation.

## Unité et mécanismes de mesure

L’analyse porte sur un **épisode de recommandation** décrit par un commentaire, éventuellement relié à une réponse de questionnaire. Chaque épisode peut mobiliser plusieurs sources. La plateforme où paraît un commentaire est une métadonnée, le canal déclaré est une variable d’enquête et le canal repéré dans le texte est une étiquette. L’âge reste déclaré ou inconnu. La catégorie éditoriale « Young Adult » décrit des livres.

| Élément | Opération effectuée | Limite |
| --- | --- | --- |
| Présence du facteur | Annotation ou indice textuel avec extrait vérifiable | Une non-détection peut être un faux négatif |
| Polarité textuelle | Positive, négative, mixte ou incertaine | La polarité ne mesure pas l’effet causal |
| Intensité exprimée | À définir et faire annoter | Le moteur ne transforme pas les adverbes en score |
| Dimension perçue | Réponse ordinale séparée, 1–5, avec refus possible | Les ancres et l’équivalence entre groupes restent à valider |
| Importance déclarée | Question distincte proposée pour une version ultérieure | L’échelle de perception ne renseigne pas l’importance |
| Confiance exprimée | Indice lexical ou annotation, envers la recommandation | Peut rester indéterminée malgré un avis favorable sur le livre |
| Confiance déclarée | Réponse ordinale directe recueillie séparément | Les douze cas fictifs la laissent vide |
| Confiance prédite | Tâche future sur une cible déclarée indépendante | Aucun score LTS ni calibration disponibles |

## Plan d’étude

- H1. L’expertise et l’affinité perçues sont associées à la confiance déclarée. Mesurer les dimensions et la confiance avec des questions séparées.
- H2. La direction de l’association entre popularité et confiance varie selon le contexte. Examiner aussi les mentions négatives et les motivations opposées.
- H3. Les canaux sociaux et institutionnels présentent des profils de mentions différents. Examiner les sources multiples, les données manquantes et l’âge inconnu.
- Recruter selon un plan justifié, faire valider la tranche 18–25 ans et consigner les refus. Contrôler les dépendances entre épisodes du même participant. Rapporter les langues et les canaux sous-couverts.
- Conduire un pilote à double annotation indépendante avant d’ouvrir les indices automatiques. Enregistrer les désaccords par étiquette, adjudication, accord observé et kappa par étiquette lorsque ses hypothèses sont satisfaites. [Mesures et accord inter-annotateurs](https://sklearn.org/stable/modules/model_evaluation.html)
- Geler le protocole, les versions du corpus, l’ordre temporel et les groupes. Un tableau de cooccurrences motive une hypothèse. Une étude observationnelle ne suffit pas à établir une relation causale.

## Grille interne sur 100

| Dimension | Avant | Après | Justification et prochaine preuve |
| --- | ---: | ---: | --- |
| Alignement | 6/25 | 16/25 | Le parcours passe du catalogue à l’épisode de découverte. Il reste à documenter les relations et les tendances sur des corpus autorisés. |
| Données | 2/15 | 4/15 | Import privé, provenance et contrôle de qualité. Le corpus scientifique et la vérification de représentativité restent à constituer. |
| Mesure de confiance | 0/15 | 6/15 | Déclaration et expression sont séparées. Validation des échelles, importance et calibration restent à faire. |
| NLP et modèles | 0/10 | 4/10 | Baseline lexicale et tests de comportement. Pas de jeu indépendant, d’apprentissage ni d’évaluation multilingue. |
| Utilité professeur | 2/15 | 9/15 | Études et annotation avec exports sans programmer. Collecte publique supervisée, double codage et statistiques d’inférence restent ouverts. |
| Qualité logicielle | 4/5 | 4/5 | Services séparés, tests et migrations. Limites de capacité et API documentaire à approfondir. |
| Sécurité | 3/5 | 3/5 | Isolation testée et minimisation. La rétention, l’effacement, le partage et l’hébergement institutionnel restent à valider. |
| Reproductibilité | 3/5 | 4/5 | Lots SHA-256, versions et manifeste. Il reste à figer des partitions de validation et le registre d’expériences. |
| Ergonomie | 3/5 | 4/5 | Le laboratoire est central après connexion. Une évaluation avec le professeur et un audit d’accessibilité restent nécessaires. |
| Total | 23/100 | 54/100 | Appréciation interne fondée sur les preuves ci-dessus. |

Les scores sont des évaluations du niveau de préparation. L’autorisation de collecte, la sécurité du traitement et la validation des mesures conditionnent l’usage scientifique.
