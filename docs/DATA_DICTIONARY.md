# Dictionnaire

L’import attend un CSV UTF-8, BOM accepté, avec séparateur virgule et échappement CSV standard. Les sept colonnes ci-dessous sont obligatoires et peuvent être réordonnées. La taille maximale est de 512 Kio et le nombre de lignes de données de 1 000.

| Champ | Règle |
| --- | --- |
| title | Texte non vide, 200 caractères |
| author | Texte non vide, 160 caractères |
| genre | Libellé éditorial non vide, 60 caractères |
| language | Code de deux ou trois lettres, suffixe alphanumérique accepté, stocké en minuscules |
| year | Année entière comprise entre 1 et l’année courante |
| description | Texte facultatif, 1 500 caractères. Cellule vide acceptée |
| url | Lien HTTP(S) facultatif sans identifiants, 500 caractères après normalisation |

La déduplication compare le titre et l’auteur après normalisation Unicode, espaces, casse et accents. Les différentes éditions d’un même couple titre–auteur sont fusionnées au niveau du catalogue. Le rapport conserve la provenance déclarée, le SHA-256, les comptes de qualité et jusqu’aux 30 premiers incidents. Le fichier brut et le nom transmis par le navigateur ne sont pas stockés. Pour une description contenant une virgule, entourer le champ entier de guillemets.
