# TP – Gestion d'un parc informatique (G5 / G6)

Application Python de gestion d'un parc informatique — **Tkinter + SQLite + architecture MVC**.

## Contenu du dossier

```
Parc_Informatique_G5_G6/
├── application/                  ← CODE SOURCE (MVC)
│   ├── model.py                  Modèle : accès SQLite (aucun code Tkinter)
│   ├── view.py                   Vue : fenêtre Tkinter (formulaire, boutons, Treeview)
│   ├── controller.py             Contrôleur : validation + liaison modèle <-> vue
│   ├── main.py                   Point d'entrée (instancie M, V, C puis mainloop)
│   ├── donnees_test.py           Jeu d'essai : 14 équipements fictifs
│   └── parc_informatique.db      ← FICHIER SQLITE GÉNÉRÉ (14 équipements)
├── tests/
│   ├── test_parc.py              19 tests automatisés (unittest)
│   └── resultats_tests.txt       Sortie des tests (19/19 OK)
├── schemas/
│   ├── diagrammes/               Cas d'utilisation, flux des tâches, IHM abstraite,
│   │                             architecture MVC, schéma BDD (.png, .svg, sources .dot)
│   ├── maquette/                 Maquette de l'IHM : .drawio (diagrams.net) + .png + .svg
│   └── ihm_concrete/             IHM concrète annotée + 9 captures de l'application réelle
└── rapport/
    ├── Rapport_Parc_Informatique_G5_G6.docx
    └── Rapport_Parc_Informatique_G5_G6.pdf   (9 pages)
```

## Lancer l'application

Prérequis : Python 3.8+ avec Tkinter (inclus dans l'installateur Windows de python.org ;
sous Linux : `sudo apt install python3-tk`). Aucune bibliothèque externe.

```bash
cd application
python main.py
```

Recharger le jeu d'essai (base propre de 14 équipements) :

```bash
python donnees_test.py --reset
```

## Lancer les tests

Depuis la racine du dossier :

```bash
python -m unittest -v tests/test_parc.py
```

Les tests utilisent une base SQLite en mémoire : ils ne modifient pas `parc_informatique.db`.

## Fonctionnalités

| Tâche | Comment |
|---|---|
| Ajouter | Remplir les 6 champs → **Ajouter** (série obligatoire et unique, insensible à la casse) |
| Rechercher | Remplir un ou plusieurs champs (type, localisation, état, série…) → **Rechercher** ; ou taper dans **Recherche rapide** (filtre en direct) |
| Modifier | Cliquer une ligne (formulaire pré-rempli) → corriger → **Modifier** |
| Supprimer | Cliquer une ligne → **Supprimer** → confirmer |
| Afficher tout | **Afficher tout**, trié selon **Trier par** (Type / Localisation) |
| Quitter | **Quitter** (avec confirmation) |

Ouvrir la maquette : glisser `schemas/maquette/04_maquette_ihm.drawio` sur https://app.diagrams.net
