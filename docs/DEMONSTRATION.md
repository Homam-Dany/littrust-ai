# Démonstration de l’incrément bibliographique

1. Démarrer l’instance avec les données de démonstration. Montrer la provenance des notices et le nombre de livres.
2. Se connecter comme chercheur. Préparer un CSV avec une notice autorisée, un titre absent du catalogue et un genre existant ou nouveau.
3. Importer la notice et lire le rapport. La rechercher par titre et ouvrir sa fiche. Rejouer le même import pour vérifier l’idempotence.
4. Préparer un fichier de travail avec une année invalide. Observer son rejet et vérifier que le nombre de livres n’a pas évolué.
5. Ouvrir une session lecteur, choisir le genre de la notice, puis lire l’explication de la suggestion.
6. Présenter les hypothèses de recherche et les étapes restant à réaliser pour les tester.

Le test automatisé sous `tests/e2e/smoke.py` parcourt la connexion, la publication, la fiche, l’inscription, les préférences et la navigation mobile.
