# Notebooks exploratoires

Les trois notebooks exécutent le même validateur que l’API sur le catalogue de démonstration. Les sorties comptent et visualisent les notices bibliographiques. Aucun chiffre de cette série ne décrit les lecteurs.

Pour exécuter depuis la racine avec le backend déjà synchronisé, utiliser Jupyter et Matplotlib dans le même interpréteur que les dépendances backend. Par exemple avec uv :

```text
uv run --project apps/backend --locked --with notebook --with matplotlib jupyter notebook notebooks
```

Les notebooks sur le NLP, les interactions, la segmentation, la calibration et le benchmark dépendront de la collecte, du dictionnaire de variables et des partitions prévues au [protocole](../RESEARCH_PROTOCOL.md).
