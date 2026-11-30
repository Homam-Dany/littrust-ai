# Dépannage

- **Port occupé**. Choisir un autre LITTRUST_PORT dans .env, relancer Compose et utiliser le port indiqué.
- **Service en attente**. Consulter `docker compose ps -a` puis `docker compose logs --tail 80 db api web`. Vérifier en particulier la cohérence du secret PostgreSQL et la migration.
- **Mode incompatible**. Vérifier le nom de projet et le volume. Configurer un nouveau stockage pour le deuxième mode.
- **Import rejeté**. Lire les incidents de ligne, vérifier le séparateur, les sept colonnes et l’encodage UTF-8.
- **Connexion temporairement bloquée**. Le quota réautorise les demandes après une minute. En cas d’oubli du mot de passe, contacter l’exploitant de l’instance.
