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
