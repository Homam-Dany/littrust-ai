# Guide administrateur

## Créer le premier administrateur

Lancer la commande ci-dessous depuis la racine du projet et remplacer l’adresse par celle du compte. Le terminal demande un mot de passe de 12 à 128 caractères, puis sa confirmation. Il affiche l’adresse e-mail de connexion une fois le compte créé.

```text
docker compose exec api python -m littrust.cli add-account admin@example.org --role admin
```

Dans l’application, cliquez sur **Connexion**. Le rôle admin ouvre l’écran **Administration**. L’inscription publique crée des comptes lecteurs. Le tableau d’administration permet de rechercher et filtrer les comptes et de modifier les rôles lecteur et chercheur. Un changement de rôle révoque les sessions du compte concerné. Les modifications sont consignées dans les journaux de l’API avec les identifiants internes des comptes.

Les administrateurs sont créés via la CLI. Leurs comptes apparaissent en consultation dans le tableau. Les rapports d’import restent accessibles à leur propriétaire chercheur.

## Exploitation

Garder les deux modes dans des projets Compose et des volumes distincts. Vérifier `docker compose ps` et `/api/v1/health/ready` avant une séance. Pour diagnostiquer une requête, utiliser la valeur `X-Request-ID` dans les journaux de l’API. Le proxy désactive les journaux d’accès contenant les URL.

## Sauvegarde et essai de restauration

```text
docker compose exec -T db pg_dump -U littrust -d littrust -Fc -f /tmp/littrust.dump
docker compose cp db:/tmp/littrust.dump ./backups/littrust.dump
docker compose exec -T db createdb -U littrust littrust_restore
docker compose exec -T db pg_restore -U littrust -d littrust_restore --exit-on-error /tmp/littrust.dump
docker compose exec -T db psql -U littrust -d littrust_restore -c "SELECT count(*) FROM books;"
```

Créer le dossier `backups` avant la copie. Protéger le fichier sauvegardé et conserver des versions datées. Pour restaurer une sauvegarde sélectionnée, la copier dans le conteneur vers `/tmp/littrust.dump`, puis travailler sur une base cible vide nommée différemment. Vérifier également les comptes, imports et versions de migration avant toute bascule. Le dump contient les tables de l’instance, y compris les comptes et les empreintes de sessions.
