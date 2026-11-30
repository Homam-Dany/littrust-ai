# Audit de sécurité et confidentialité

| Contrôle | Preuve et limite |
| --- | --- |
| Mot de passe et sessions | Argon2id dans `auth.py`. Cookies HttpOnly, SameSite strict, Secure selon configuration, durée limitée et révocation par changement de rôle. Essais API existants. |
| Accès au laboratoire | `Researcher` exige le rôle. `OwnedStudy` filtre l’identifiant et le propriétaire. Les routes de lots, observations et export retournent 404 pour une étude étrangère. Tests `test_lab_api.py`. |
| Administrateur et lecteur | Les tests contrôlent le refus d’accès des deux rôles au corpus privé. Les droits d’exploitation de la machine et de PostgreSQL restent plus larges que les droits applicatifs. |
| Requêtes d’écriture | En-tête applicatif et absence de CORS public. Le test d’un import sans en-tête est refusé. Configuration nginx sur boucle locale et limites de corps. |
| Imports et SQL | Validation structurée, taille/mode/consentement, texte préservé et rapports sans contenu de ligne. SQLAlchemy paramètre les valeurs. Aucun chemin ni une URL fournis par le chercheur ne sont utilisés pour une requête serveur. |
| XSS et données | Interpolation Angular des textes, CSP de la passerelle, téléchargements propres au rôle. Aucun rendu HTML des observations. |
| Minimisation | Identifiants de participant limités à des codes préalables et transformés par HMAC distinct par étude. Tests du refus d’identifiants directs détectables. Les récits libres peuvent réidentifier une personne. |
| Exports | Agrégats par défaut. JSON individuel après confirmation du propriétaire. Les tableaux de comptes restent privés, en particulier pour petits effectifs. Vérifier chaque diffusion avec l’établissement. |
| Appels sortants | Analyse locale déterministe. Aucun client d’IA externe ou service de collecte automatisée dans le flux. |
| Journaux | Métadonnées opérationnelles et événements de rôle. La rétention, la supervision et le journal d’export restent à concevoir. |
| Audit des dépendances | Résultats npm, OSV et Gitleaks dans [les résultats de tests](RESULTATS_TESTS.md). Les avis des images système demandent une analyse d’images fonctionnelle. |

## Risques restant avant exploitation scientifique réelle

- **P0** Définir le traitement, le responsable, la population, les droits des personnes et le circuit de consentement/retrait. Qualifier les formalités avec l’institution. La preuve de droits saisie dans l’application est une attestation locale. [Conditions publiées par la CNDP](https://www.cndp.ma/conditions/)
- **P0** Choisir hébergement, HTTPS, chiffrement des sauvegardes, purge et rétention. Restreindre les administrateurs de l’hôte et vérifier les procédures d’effacement.
- **P1** Autres chercheurs ou annotateurs invités, journal d’accès et séparation des tâches. L’accès actuel repose sur le propriétaire unique.
- **P1** Tester les conditions de charge et mettre la limitation des connexions au niveau de l’infrastructure si plusieurs utilisateurs partagent la passerelle.

L’audit est défensif sur le projet autorisé. Les validations juridiques, l’audit complet de l’infrastructure et la certification relèvent des instances compétentes.
