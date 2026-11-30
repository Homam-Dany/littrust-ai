# Guide chercheur

Le parcours scientifique commence dans **Laboratoire** après connexion. Suivre le [guide de prise en main](../research_handover/04_GUIDE_PRISE_EN_MAIN_CHERCHEUR.md). La section ci-dessous concerne le catalogue public.

LitTrust AI étudie les canaux de découverte et les facteurs de confiance exprimés par les jeunes adultes. Les hypothèses, l’échantillonnage proposé, la séparation des partitions et les mesures à calculer figurent dans le [protocole](../RESEARCH_PROTOCOL.md).

1. Demander à l’administrateur de l’instance de créer un compte chercheur via la CLI. Ouvrir **Imports** après connexion.
2. Préparer un fichier conforme au [dictionnaire](DATA_DICTIONARY.md). Vérifier les droits et indiquer une source attribuable et le statut de licence. La validation doit porter sur des notices destinées au catalogue public.
3. Charger le CSV, confirmer la publication et examiner le rapport. La présence d’une erreur rejette le lot. Corriger les lignes signalées et réimporter le fichier. L’historique montre vos 50 derniers rapports.
4. Rechercher les titres validés dans le catalogue. Pour reproduire un import, conserver la version d’origine du fichier dans un emplacement autorisé et confronter son SHA-256 au rapport.

Pour le futur corpus, faire approuver les questions sur chaque dimension, figer le guide d’annotation puis mesurer l’accord sur une double annotation pilote. Les recommandations disponibles utilisent les genres enregistrés. Le laboratoire conserve les versions des questionnaires et les annotations. Il exporte les résultats descriptifs. La collecte publique, les expérimentations NLP supervisées et les comparaisons confirmatoires restent à développer. Aucune métrique de recherche ne peut être tirée des notices de démonstration.
