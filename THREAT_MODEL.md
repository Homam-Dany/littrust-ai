# Modèle de menace

| Frontière | Risque | Mesure du socle |
| --- | --- | --- |
| Navigateur → API | Falsification de requête, vol de session | Origine unique, en-tête requis pour écriture, cookie HttpOnly, SameSite strict, jeton opaque |
| Identité → ressource | Surélévation, accès à l’import d’un autre chercheur | Rôles vérifiés côté serveur, filtre par propriétaire et révocation des sessions lors d’un changement de rôle |
| CSV → base | Surcharge, formules de tableur, données non conformes | Limites octets/lignes, schéma strict, refus des cellules de type formule, transaction |
| Affichage | Interprétation de HTML importé | Interpolation Angular avec échappement, CSP |
| Déploiement → stockage | Exposition réseau et fuite de secrets | PostgreSQL sur réseau interne, ports sur loopback, .env ignoré |
| Research → catalogue | Exposition de réponses individuelles | Contrat bibliographique strict. Les corpus d’observations nécessiteront leur propre registre et stockage |
