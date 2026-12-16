"""
donnees_test.py — Remplit la base avec des équipements fictifs (jeu d'essai).

Usage :
    python donnees_test.py           # ajoute les équipements absents
    python donnees_test.py --reset   # vide la table puis recharge le jeu d'essai
"""

import os
import sys

from model import ParcModel, SerieExistanteError

CHEMIN_BDD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parc_informatique.db")

EQUIPEMENTS_FICTIFS = [
    # type,        marque,     modèle,                  série,          localisation,                  état
    ("PC",         "Dell",     "OptiPlex 7010",         "DL-7010-A01",  "Bât. A - Bureau 101",         "Opérationnel"),
    ("PC",         "HP",       "EliteDesk 800 G6",      "HP-800-A02",   "Bât. A - Bureau 102",         "Opérationnel"),
    ("PC",         "Lenovo",   "ThinkCentre M70q",      "LN-M70Q-B03",  "Bât. B - Salle TP 2",         "En panne"),
    ("Portable",   "Lenovo",   "ThinkPad T14",          "LN-T14-C04",   "Bât. C - Direction",          "Prêté"),
    ("Portable",   "Dell",     "Latitude 5440",         "DL-5440-C05",  "Bât. C - Secrétariat",        "Opérationnel"),
    ("Portable",   "Apple",    "MacBook Air M2",        "AP-MBA-C06",   "Bât. C - Communication",      "Opérationnel"),
    ("Imprimante", "HP",       "LaserJet Pro M404",     "HP-M404-A07",  "Bât. A - Couloir RDC",        "Opérationnel"),
    ("Imprimante", "Canon",    "i-SENSYS MF445",        "CN-MF445-B08", "Bât. B - Salle des profs",    "Hors service"),
    ("Routeur",    "Cisco",    "ISR 1100",              "CS-ISR-S09",   "Bât. A - Salle serveurs",     "Opérationnel"),
    ("Switch",     "Netgear",  "GS724T",                "NG-GS724-S10", "Bât. A - Salle serveurs",     "Opérationnel"),
    ("Écran",      "Samsung",  "S24R350",               "SM-S24-B11",   "Bât. B - Salle TP 2",         "Opérationnel"),
    ("Écran",      "LG",       "27UL500",               "LG-27UL-A12",  "Bât. A - Bureau 101",         "En panne"),
    ("Serveur",    "Dell",     "PowerEdge R250",        "DL-R250-S13",  "Bât. A - Salle serveurs",     "Opérationnel"),
    ("Scanner",    "Epson",    "WorkForce DS-530",      "EP-DS530-C14", "Bât. C - Secrétariat",        "Prêté"),
]

CHAMPS = ("type", "marque", "modele", "numero_serie", "localisation", "etat")


def charger(modele, reset=False):
    if reset:
        modele.connexion.execute("DELETE FROM equipements")
        modele.connexion.execute("DELETE FROM sqlite_sequence WHERE name = 'equipements'")
        modele.connexion.commit()
    ajoutes = 0
    for ligne in EQUIPEMENTS_FICTIFS:
        try:
            modele.ajouter_equipement(dict(zip(CHAMPS, ligne)))
            ajoutes += 1
        except SerieExistanteError:
            pass  # déjà présent
    return ajoutes


if __name__ == "__main__":
    m = ParcModel(CHEMIN_BDD)
    n = charger(m, reset="--reset" in sys.argv)
    print(f"{n} équipement(s) ajouté(s). Total dans la base : {m.compter()}")
    m.fermer()
