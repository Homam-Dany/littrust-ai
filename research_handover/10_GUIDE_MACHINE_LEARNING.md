# Machine Learning

La version livrée exécute localement `fr-lexical-1`, une méthode à règles. Pour la rejouer, sélectionner l’étude, cliquer sur **Lancer l’analyse lexicale** et relever sous **Résultats et exports** la version et les empreintes du manifeste. L’API conserve les étiquettes, leurs extraits et l’abstention par observation.

Pour un premier benchmark, préparer un export privé autorisé et les annotations finales. Exclure les cas synthétiques. Scinder par participant, contrôler les recouvrements d’œuvres, dates et textes proches, figer le jeu final. Comparer la règle et la fréquence majoritaire avec TF–IDF + régression logistique ou SVM. Réserver les comparaisons profondes au corpus et au budget qui les justifient.

Rapporter couverture, abstention, F1, précision et rappel par étiquette, effectifs, erreurs et sous-groupes. Pour la confiance, collecter la cible indépendamment des entrées et comparer à une médiane ordinale. Documenter calibration et erreur absolue.

L’apprentissage, le registre des modèles et les expériences en navigateur sont des jalons futurs. [Audit des modèles](../reports/audit/AUDIT_MODELES_IA.md)
