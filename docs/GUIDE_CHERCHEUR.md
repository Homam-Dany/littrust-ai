# Guide chercheur

Le parcours scientifique commence dans **Laboratoire** après connexion avec un compte **Chercheur**.

## Mener une étude pilote

1. Dans **Nouvelle étude**, choisir **Utiliser le modèle Découverte littéraire et confiance**. Adapter la problématique, la population, les hypothèses et le plan d’analyse.
2. Dans **Questionnaire**, choisir **Formulaire en ligne**. Adapter le titre et la notice. Enregistrer une version et ouvrir son aperçu dans **Collecte**.
3. Sélectionner la version et figer le protocole. Cette action rend les champs du protocole en lecture seule. Ouvrir la collecte. En mode recherche, renseigner la référence de l’autorisation et attester que la notice décrit les modalités de participation et de retrait.
4. Créer un lien individuel par participant. Le lien fonctionne pendant sept jours et accepte une réponse. Le chercheur transmet lui-même le lien. L’espace **Collecte** affiche les invitations créées et les réponses reçues. La clôture invalide les liens encore inutilisés.
5. Dans **Annotations**, vérifier les sources de découverte, les canaux consultés et les extraits signalés. L’onglet **Équipe** permet d’inviter un autre compte chercheur. Il retrouve l’étude dans **Études partagées**. Après la remise des deux annotations, comparer les catégories et revoir son codage en conservant la première révision.
6. Dans **Résultats et exports**, choisir la cohorte et l’origine des étiquettes. Le PDF présente les résultats descriptifs. Le ZIP contient le PDF, les agrégats CSV, le dictionnaire et le manifeste. Le ZIP privé ajoute les observations de la sélection sur confirmation.

Le formulaire en ligne recueille une recommandation par réponse. Le **Guide de questions** reste disponible pour les entretiens et les collectes externes. [Guide détaillé](../research_handover/04_GUIDE_PRISE_EN_MAIN_CHERCHEUR.md)

## Ouvrir une démonstration sur téléphone

Compose écoute sur la boucle locale par défaut. Pour un essai sur un téléphone connecté au même réseau privé, configurez `LITTRUST_BIND_ADDRESS` avec l’adresse IPv4 locale de l’ordinateur dans le fichier `.env`, puis relancez Compose. Ouvrez l’application via cette même adresse sur l’ordinateur pour que les invitations utilisent une adresse accessible au téléphone. Utilisez des réponses fictives pour cette démonstration. Une diffusion en mode recherche demande une instance autorisée avec HTTPS.

## Alimenter le catalogue public

LitTrust AI étudie les canaux de découverte et les facteurs de confiance exprimés par les jeunes adultes. Les hypothèses, l’échantillonnage proposé, la séparation des partitions et les mesures à calculer figurent dans le [protocole](../RESEARCH_PROTOCOL.md).

1. Demander à l’administrateur de l’instance de créer un compte chercheur via la CLI. Ouvrir **Imports** après connexion.
2. Préparer un fichier conforme au [dictionnaire](DATA_DICTIONARY.md). Vérifier les droits et indiquer une source attribuable et le statut de licence. La validation doit porter sur des notices destinées au catalogue public.
3. Charger le CSV, confirmer la publication et examiner le rapport. La présence d’une erreur rejette le lot. Corriger les lignes signalées et réimporter le fichier. L’historique montre vos 50 derniers rapports.
4. Rechercher les titres validés dans le catalogue. Pour reproduire un import, conserver la version d’origine du fichier dans un emplacement autorisé et confronter son SHA-256 au rapport.

Pour le futur corpus, faire approuver les questions sur chaque dimension, figer le guide d’annotation puis mesurer l’accord sur une double annotation pilote. Les recommandations disponibles utilisent les genres enregistrés. Le laboratoire conserve les versions des questionnaires et les annotations. Les expérimentations NLP supervisées et les comparaisons confirmatoires restent à développer sur un corpus humain autorisé. Aucune métrique de recherche ne peut être tirée des notices de démonstration.
