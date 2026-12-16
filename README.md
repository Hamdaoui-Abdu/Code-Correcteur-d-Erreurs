# Code Correcteur d'Erreurs

**Projet Python de compression et de sécurisation des données**

## Présentation

Ce projet consiste à développer une application permettant de compresser des données textuelles à l'aide de l'algorithme de Huffman, puis de sécuriser les données compressées grâce au chiffrement AES-128-GCM.

L'application propose également une interface graphique développée avec Tkinter.

## Fonctionnalités

- Compression des données avec l'algorithme de Huffman.
- Génération et sauvegarde des métadonnées nécessaires à la décompression.
- Regroupement des données compressées et des métadonnées dans une archive ZIP.
- Chiffrement AES-128-GCM.
- Déchiffrement et extraction des données.
- Décompression et reconstruction du fichier original.
- Vérification de l'intégrité par comparaison des données originales et reconstruites.

## Technologies utilisées

- Python 3
- Huffman Coding
- AES-128-GCM
- Bibliothèque Cryptography
- Tkinter
- ZIP

## Structure du projet

```text
Code-Correcteur-d-Erreurs/
├── documents/
│   └── texte_original.txt
├── src/
│   ├── __init__.py
│   ├── ascii_encoder.py
│   ├── crypto.py
│   └── huffman.py
├── screenshots/
├── interface.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

```bash
git clone URL_DU_DEPOT
cd Code-Correcteur-d-Erreurs
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Sous Linux, si Tkinter n'est pas installé :

```bash
sudo apt install python3-tk
```

## Exécution

Pour lancer le programme principal :

```bash
python main.py
```

Pour lancer l'interface graphique :

```bash
python interface.py
```

## Résultat

Le programme effectue la compression, le chiffrement, le déchiffrement et la décompression des données. La vérification finale permet de confirmer que le fichier reconstruit est identique au fichier original.

## Auteur

**Hamdaoui Abdelbari**

ENSA Oujda — Cycle Ingénieur en Cyber-Security
