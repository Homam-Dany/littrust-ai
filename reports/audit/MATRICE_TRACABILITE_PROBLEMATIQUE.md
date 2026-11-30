# Traçabilité de la problématique

| Exigence | Situation avant | Fonction et fichiers | Données et méthode | Preuve et niveau | Limite et action |
| --- | --- | --- | --- | --- | --- |
| 1. Collecter | Notices seulement | `lab_api.py` questionnaire et corpus | CSV/JSON, provenance, consentement et version | Tests d’import, opérationnel en pilote | Collecte humaine et autorisations à obtenir |
| 2. Structurer | Schéma bibliographique | `lab_schemas.py`, `lab_ingestion.py`, migration 0002 | Doublon par étude, texte normalisé, métadonnées et version, SHA-256, qualité | Rejet et idempotence testés | Contrôler manuellement les quasi-doublons et le texte sensible |
| 3. Identifier jeunes lecteurs | Âge absent | `lab_schemas.py`, `lab_metrics.py` | Tranche déclarée, filtre 18–25, âge inconnu | Tests 6 cas jeunes fictifs sur 12 et cas questionnaire | Plan d’échantillonnage et validation externe |
| 4. Identifier sources | Absente | `lab_nlp.py`, `annotation.html` | Codes multilabel, plateforme séparée, extraits | Cas 1–4, 10–12 testés sur le comportement | Corpus indépendant pour les mentions implicites et ambiguës |
| 5. Cartographier sources | Comptes de livres par genre | `lab_metrics.py`, `results.html` | Fréquences et cooccurrences par observation | Vue et export vérifiés sur le pilote | Réseaux et Sankey après données relationnelles suffisantes |
| 6. Expertise | Absente | `lab_nlp.py`, `lab_schemas.py` | Mention, polarité, perception 1–5 distincte | Cas 1, 5, 7 et contrôle de distribution | Valider les ancres et l’accord |
| 7. Affinité | Préférences du lecteur | `lab_nlp.py`, `lab_metrics.py` | Proximité exprimée et dimension déclarée | Cas 2 et 5 | Corpus français réel et mesures indépendantes |
| 8. Popularité | Absente | `lab_nlp.py` | Mentions d’exposition, positivité ou méfiance | Cas 3, 6 | Mesurer la causalité seulement avec un dispositif adapté |
| 9. Authenticité | Absente | `lab_nlp.py` | Sincérité perçue et indices textuels | Cas 4 | Vérification de la sincérité objective hors périmètre |
| 10. Mesurer confiance | Pas de cible | `lab_schemas.py`, `lab_metrics.py` | Déclarée 1–5 et expression textuelle séparées | Cas 3, 6–9, test questionnaire avec valeur logicielle 4 | Aucun LTS validé. Collecter des critères et des mesures humaines |
| 11. Relations | Aucune | `lab_metrics.py`, `results.html` | Source × facteur avec dénominateurs | Matrice et export calculés | Données groupées et tests d’hypothèse après échantillonnage |
| 12. Exploiter | Guide et notebooks bibliographiques | Laboratoire, export, manifeste | JSON, CSV, historiques, cohortes, version et empreintes | Parcours Playwright isolé, revues API | Éthique et accès, statistiques confirmatoires et validation hors échantillon |

Les preuves renvoient à `apps/backend/tests/test_lab_api.py`, `apps/backend/tests/test_lab_nlp.py` et `tests/e2e/smoke.py`. Les extraits et comptes du pilote sont fictifs. Les essais évaluent les logiciels et le branchement des données.
