"""
main.py — Point d'entrée de l'application « Gestion du parc informatique ».

1. Instancie le modèle   (base SQLite)
2. Instancie la vue      (fenêtre Tkinter)
3. Instancie le contrôleur (lien modèle <-> vue)
4. Lance la boucle Tkinter

Lancement :  python main.py
"""

import os

from model import ParcModel, TYPES, ETATS, TRIS
from view import ParcView
from controller import ParcController

DOSSIER = os.path.dirname(os.path.abspath(__file__))
CHEMIN_BDD = os.path.join(DOSSIER, "parc_informatique.db")


def main():
    modele = ParcModel(CHEMIN_BDD)
    vue = ParcView(TYPES, ETATS, list(TRIS))
    ParcController(modele, vue)
    vue.mainloop()


if __name__ == "__main__":
    main()
