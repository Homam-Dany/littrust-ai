# Audit fonctionnel

| Fonction | Catégorie | État et justification |
| --- | --- | --- |
| Connexion, chercheurs et isolation | A | Fonctionnels. Ils conditionnent l’accès aux études et observations privées. Vérification API et navigateur. |
| Étude, hypothèses, population et période | A | Édition et reprise dans le laboratoire. La période du protocole est descriptive et les dates d’observation restent des valeurs importées. |
| Corpus et qualité | A | CSV/JSON privés, limites, provenance, minimisation, doublons et lots. Excel, Parquet et connecteurs restent à réaliser. |
| Questionnaire | A | Rédaction et versions, import de réponses consenties avec version identifiée. Collecte assurée par un outil institutionnel validé. |
| Annotation | A | Sources multilabel, quatre facteurs et polarités, confiance exprimée et note. Les extraits saisis sont vérifiés et les révisions sont conservées. |
| Analyse textuelle | A | Indices français, révision humaine, abstention pour les autres langues. Entraînement, thèmes et analyse d’arguments restent à réaliser. |
| Résultats et exports | A | Fréquences, unités, sélection d’âge, liens source × facteur, mesures ordinales et exports CSV/JSON. Tests d’inférence et automatisation de publications restent à faire. |
| Catalogue bibliographique | B | Utile pour documenter les livres et démontrer une source éditoriale. Son volume ne renseigne pas la population. Les imports bibliographiques restent dans un écran séparé. |
| Suggestion par genre | C | Règle transparente, fonctionnalité secondaire pour les lecteurs. Une expérience trust-aware nécessite des mesures et interactions autorisées. |
| Comptes publics, thème et présentation | C | Aident à la prise en main et à la démonstration. Aucun élargissement pendant l’audit. |
| Chatbot, RAG et Big Data | D dans ce jalon | Absents. Leur coût serait prématuré tant que collecte et évaluation indépendantes sont indisponibles. |

## Scénario professeur demandé

| Étapes | Parcours constaté après correction |
| --- | --- |
| 1–3 · Connexion, étude, hypothèses et population | Test de bout en bout, création et réouverture. |
| 4–6 · Questionnaire, import et qualité | Instrument versionné, import du pilote et lecture du rapport dans Chromium, contrôle de mode et de consentement via API. |
| 7–11 · Annotation, analyse, sources, extraits et correction | Sélection et exécution de la baseline française, annotation révisable et preuve textuelle. L’étape d’entraînement dépend d’un jeu humain indépendant. |
| 12–14 · Comparaisons, statistiques et graphiques | Cooccurrences, distributions descriptives et tableaux selon le filtre. Inférence statistique et cartographie des interactions restent ouvertes. |
| 15–16 · Export et reproductibilité | Téléchargement du rapport JSON dans Chromium, CSV et export privé vérifiés côté API. L’empreinte du manifeste reste stable lors d’une relance sur le même corpus. |

Les échecs, avertissements et limites de vérification figurent dans [les résultats de tests](RESULTATS_TESTS.md).
