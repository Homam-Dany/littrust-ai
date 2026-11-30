# API REST

Préfixe `/api/v1`. Voir [OpenAPI en local](http://127.0.0.1:8080/api/v1/docs).

| Méthode et chemin | Accès et données |
| --- | --- |
| GET /catalog/overview | Public, totaux bibliographiques et mode |
| GET /books | Public, filtres q et genre, offset, limit (1–100) |
| GET /books/{id} | Public, fiche et provenance |
| POST /auth/register | E-mail, mot de passe, création d’un lecteur et cookie |
| POST /auth/login | E-mail, mot de passe, ouverture de session |
| POST /auth/logout | Expiration du cookie et révocation du jeton |
| GET /auth/me | Compte lié au cookie |
| PUT /profile/preferences | Session, objet genres contenant au plus 12 libellés existants |
| GET /recommendations/personalized | Session, livres et genre justificatif |
| GET /datasets | Chercheur, 50 rapports les plus récents du compte |
| POST /datasets/import | Chercheur, corps text/csv, paramètres source, license et confirm_publication=true |
| GET /datasets/{id}/quality | Chercheur propriétaire du rapport |
| GET /admin/overview | Administrateur, nombre de comptes par rôle |
| GET /admin/accounts | Administrateur, liste paginée, filtres q et role |
| PATCH /admin/accounts/{id}/role | Administrateur, objet role avec reader ou researcher. Un nouveau rôle révoque les sessions existantes |
| GET /health/live, GET /health/ready | Public, état de l’application et de la connexion |

Les écritures exigent `X-LitTrust-Request: 1`. En cas de contenu CSV invalide, l’API persiste un rapport `rejected` et renvoie celui-ci. Les erreurs de protocole et d’autorisation renvoient un statut HTTP et un champ `detail`. Un nouvel envoi à l’identique par le même chercheur, avec la même source et licence, retrouve le premier rapport.

## Laboratoire

Les opérations de gestion exigent le compte chercheur propriétaire de l’étude. Les comptes chercheurs assignés disposent d’un accès réservé à la seconde annotation. En mode démo, `GET /api/v1/lab/example` est public et traite uniquement l’un des trois commentaires fictifs sélectionnables. L’exemple est calculé sans accéder à une étude.

- `GET/POST /studies` et `GET/PUT /studies/{id}` pour les études.
- `POST /studies/{id}/questionnaires` pour une version d’instrument.
- `GET /template.csv` et `GET /pilot.csv` pour les fichiers d’entrée. Le pilote est réservé au mode démo.
- `POST /studies/{id}/corpus` reçoit un corps CSV/JSON et les paramètres `kind`, `provenance`, `rights_ref`, `approved` et `questionnaire_version` selon le type. `GET /studies/{id}/batches` retrace les rapports.
- `POST /studies/{id}/analysis`, `GET /studies/{id}/observations`, `PUT /studies/{id}/observations/{observation_id}/annotation` et `GET /studies/{id}/observations/{observation_id}/revisions` couvrent les fiches et le codage.
- `POST /studies/{id}/protocol/freeze` reçoit `questionnaire_version`. La version doit avoir le format `discovery-v1`. Le protocole figé conserve les hypothèses, le plan d’analyse et l’empreinte du document.
- `GET /studies/{id}/collection` renvoie l’état et les effectifs. `PUT` reçoit `action` (`open` ou `close`), plus `approval_reference` et `approved` pour l’ouverture en recherche. `POST /studies/{id}/collection/invitations` retourne le jeton au moment de sa création.
- `GET /questionnaire` et `POST /questionnaire` attendent l’en-tête `X-LitTrust-Invitation`. Le POST prend le texte, le consentement, la source initiale, les canaux consultés et les mesures ordinales facultatives. L’en-tête `X-LitTrust-Request: 1` reste requis pour écrire. Un lien consommé, clôturé ou expiré renvoie 410.
- `PUT /studies/{id}/reviewer` assigne un autre chercheur par e-mail et `DELETE` retire son accès. `GET /shared` liste les études assignées. `GET /shared/{id}/observations` présente les observations et la propre annotation du collègue. `PUT /shared/{id}/observations/{observation}` remet la seconde annotation. `GET /studies/{id}/comparison` compare les deux premières remises.
- `GET /studies/{id}/summary` et `POST /studies/{id}/export` acceptent `layer` et `cohort`. Les formats sont `csv`, `json`, `pdf` et `zip`. Un export individuel nécessite JSON ou ZIP et `include_observations=true` avec `confirm_private=true`.
