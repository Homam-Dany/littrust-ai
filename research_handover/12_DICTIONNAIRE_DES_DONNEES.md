# Dictionnaire du laboratoire

Le modèle CSV disponible dans **Corpus** fournit les colonnes. `text` est obligatoire, les autres champs sont facultatifs selon le type du lot. Le JSON contient un tableau d’objets avec les mêmes clés.

| Champ | Type et règle |
| --- | --- |
| text | Commentaire de 1 à 3 000 caractères, le texte doit contenir un caractère non blanc |
| language | fr, en, ar, ary ou unknown. fr est traité par la baseline. |
| publication_platform | Site ou contexte de publication, sans URL ni identifiant. |
| age_band | 18-20, 21-25, 26-34, 35+, unknown. Âge inconnu imposé pour les commentaires en ligne dans ce pilote. |
| participant_code | Vide ou r- suivi de 8 à 32 caractères hexadécimaux minuscules. Transformé en pseudonyme HMAC propre à l’étude. |
| consent | yes, no, unknown. yes est requis pour un lot de questionnaire. |
| observed_on | Date ISO AAAA-MM-JJ si disponible. |
| book_title | Titre renseigné, 180 caractères au plus. |
| reported_source | Source principale déclarée, code facultatif du vocabulaire ci-dessous. |
| declared_trust | Entier 1–5 ou null/vide. |
| expertise_rating, affinity_rating, popularity_rating, authenticity_rating | Entiers 1–5 ou null/vide, chacun représente une perception distincte. |

**Codes de source** teacher, friend, family, library, bookshop, influencer, booktok, booktube, bookstagram, critic, algorithm, personal, social_other. Pour une source non donnée dans le questionnaire, laisser reported_source vide.

**Analyse** fr-lexical-1, source(s), facteurs et polarité, extraits avec index de caractères à partir de zéro, fin exclue, confiance exprimée et sentiment envers le livre. L’annotation humaine a sa propre révision et ses extraits. **Lots** numéro, empreinte SHA-256, provenance, droits, version de questionnaire et rapport. Un numéro de lot est monotone par étude, avec écarts possibles. Le contrôle de doublons compare le texte normalisé et les métadonnées structurées, le type du lot et la version d’instrument. Un même commentaire à des dates distinctes reste exploitable.
