# Audit des modèles IA

## Inventaire avant

La recommandation par genre relève d’une règle déterministe sur deux champs. Le moteur ne produit ni estimation de confiance ni modèle entraîné. Les notebooks d’origine calculent seulement des statistiques bibliographiques. Le dépôt ne contenait aucun script, poids, hyperparamètre, division train/test ni historique d’entraînement NLP.

## Après

**fr-lexical-1** traite les commentaires dont la langue déclarée est `fr`. Il reconnaît des motifs de source en contexte de découverte ou recommandation, renvoie des facteurs avec polarité et isole confiance envers un recommandant et sentiment envers le livre. Les extraits et positions sont vérifiables. Le manifeste contient les empreintes des entrées et sorties. Une absence de motif produit une abstention. Le moteur ne détecte pas la langue et n’analyse ni sarcasme complexe, ni thèmes, ni titres implicites.

Les 12 cas demandés vérifient le comportement d’une méthode conçue à partir d’exemples connus. Le diagnostic interne de concordance compare la présence d’étiquettes avec les annotations du corpus. La sélection d’exemples, la possible consultation des indices et la réalisation des tests sur des phrases déjà connues limitent l’interprétation. Une valeur F1 calculée sur ces exemples ne constitue pas une preuve de généralisation.

## Évaluation future

| Méthode | Cible et données nécessaires | Comparaison utile |
| --- | --- | --- |
| Majoritaire et lexique actuel | Sources et facteurs multilabel, corpus indépendant annoté | Fréquence de chaque label, couverture, abstention et catégories rares |
| TF–IDF + régression logistique, SVM ou Naive Bayes | Mêmes labels avec groupes participants, œuvres et quasi-doublons | F1 macro/micro, précision/rappel et confusion par label. Seuils choisis sur validation uniquement |
| Random Forest, XGBoost, MLP et LSTM | Variables suffisamment documentées, exemples par classe et contrôle de fuite | Comparer dans les mêmes partitions. Retenir une méthode complexe si gain robuste et coût justifié |
| CamemBERT et XLM-R | Corpus annoté pertinent, taille, budget et tests par langue | CamemBERT constitue un candidat français. L’arabe et la darija exigent une validation dédiée. [CamemBERT](https://aclanthology.org/2020.acl-main.645/) |
| Confiance globale future | Cote ordinale réellement déclarée, collecte indépendante et temporelle | Régression ordinale ou baseline de médiane, MAE, probabilités calibrées, analyse d’erreurs et abstention |

Les entrées de prédiction devront être disponibles au moment prévu. Exclure du scénario pré-exposition les variables recueillies après lecture et toute dérivation de la cible. Figer les groupes et conserver une partition finale tenue à part. La sélection de méthode, la calibration et l’incertitude nécessitent un protocole et un corpus réels.
