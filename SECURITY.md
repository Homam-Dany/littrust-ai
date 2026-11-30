# Sécurité

Le service Compose écoute sur l’interface de bouclage. Les secrets de base sont générés localement et stockés dans .env, ignoré par Git. Utiliser des mots de passe distincts et créer les chercheurs et administrateurs via la CLI.

Les sessions sont opaques, expirables et révocables. Seule leur empreinte est conservée. Les mots de passe sont hachés avec Argon2id. Les écritures HTTP exigent un en-tête applicatif hors liste CORS simple. Les imports sont bornés et réservés aux chercheurs, les rapports sont privés. L’administration web accepte uniquement les comptes admin existants. Elle modifie les rôles lecteur et chercheur et révoque les sessions du compte à chaque changement. Les livres validés rejoignent le catalogue public de l’instance.

Avant toute mise en réseau, vérifier HTTPS, cookies Secure, quotas réseau distribués, isolation, sauvegardes, rétention et journalisation. Signaler les problèmes en privé à l’équipe responsable du déploiement.

Les études du laboratoire, les rapports et leurs résultats sont accessibles au chercheur propriétaire. Les identifiants de participant importés deviennent des pseudonymes propres à l’étude. Les garanties d’exploitation et l’analyse des risques figurent dans [l’audit de sécurité](reports/audit/AUDIT_SECURITE.md).
