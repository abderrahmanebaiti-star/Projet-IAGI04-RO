## Projet-IAGI-04-RO: Découpe de modèles en fragments placés sur cartes GPU

Ce dépôt est dédié au Projet IAGI-04 (Découpe de modèles en fragments placés sur cartes GPU) des mini-projets de la Recherche Opérationnelle. Il contient le code qui modélise, résoud, et analyse le problème mis en place.

### Prérequis

Pour pouvoir exécuter le code proprement, il faut d'abord installer les librairies `PuLP` et `pandas`, le paquet `openpyxl` et un solveur.

Voici la commande à exécuter sur le terminal pour installer les dépendances :

```bash
python -m pip install -r requirements.txt
```

### Exécution

Pour exécuter le programme principal, utilisez la commande suivante dans le terminal :

```bash
python main.py
```

### Exécution avec sauvegarde de la sortie

Pour exécuter le programme principal tout en affichant sa sortie dans le terminal et en la sauvegardant dans un fichier `output.txt`, utilisez la commande suivante :

```bash
python main.py | tee output.txt
```
