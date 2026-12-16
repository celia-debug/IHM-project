"""
test_parc.py — Tests automatisés du parc informatique (modèle + contrôleur).

Lancement depuis la racine du projet :
    python -m unittest -v tests/test_parc.py

Les tests utilisent une base SQLite en mémoire (":memory:") et une « fausse vue »
qui imite l'interface Tkinter : cela prouve que le contrôleur est indépendant
de l'affichage (intérêt du MVC).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "application"))

from model import ParcModel, SerieExistanteError  # noqa: E402
from controller import ParcController  # noqa: E402
from donnees_test import EQUIPEMENTS_FICTIFS, CHAMPS, charger  # noqa: E402


class FausseVue:
    """Remplace la vue Tkinter : mémorise ce que le contrôleur lui demande."""

    def __init__(self):
        self.saisie = {c: "" for c in CHAMPS}
        self.liste = []
        self.infos, self.erreurs = [], []
        self.reponse_confirmation = True
        self.selection = None
        self.recherche = ""
        self.tri = "Type"
        self.statut = ""

    # méthodes appelées par le contrôleur
    def set_controleur(self, c): self.controleur = c
    def get_inputs(self): return dict(self.saisie)
    def set_inputs(self, eq): self.saisie = {c: eq.get(c, "") for c in CHAMPS}
    def afficher_liste(self, liste): self.liste = list(liste)
    def message_info(self, msg, titre="OK"): self.infos.append(msg)
    def message_erreur(self, msg, titre="Erreur"): self.erreurs.append(msg)
    def demander_confirmation(self, msg, titre=""): return self.reponse_confirmation
    def get_selection_id(self): return self.selection
    def selectionner_ligne(self, i): self.selection = i
    def get_recherche_rapide(self): return self.recherche
    def get_tri(self): return self.tri
    def vider_formulaire(self): self.saisie = {c: "" for c in CHAMPS}; self.selection = None
    def set_statut(self, t): self.statut = t
    def destroy(self): pass


def eq(type_="PC", marque="Dell", modele="OptiPlex", serie="TEST-001",
       loc="Bât. A - Bureau 1", etat="Opérationnel"):
    return dict(zip(CHAMPS, (type_, marque, modele, serie, loc, etat)))


class TestModele(unittest.TestCase):
    def setUp(self):
        self.m = ParcModel(":memory:")
        charger(self.m)

    def tearDown(self):
        self.m.fermer()

    def test_01_au_moins_10_equipements(self):
        self.assertGreaterEqual(self.m.compter(), 10)
        self.assertEqual(self.m.compter(), len(EQUIPEMENTS_FICTIFS))

    def test_02_filtre_par_type(self):
        res = self.m.rechercher_equipement({"type": "Portable"})
        self.assertEqual(len(res), 3)
        self.assertTrue(all(r["type"] == "Portable" for r in res))

    def test_03_filtre_par_localisation(self):
        res = self.m.rechercher_equipement({"localisation": "salle serveurs"})
        self.assertEqual(len(res), 3)

    def test_04_filtre_par_etat(self):
        self.assertEqual(len(self.m.rechercher_equipement({"etat": "En panne"})), 2)
        self.assertEqual(len(self.m.rechercher_equipement({"etat": "Hors service"})), 1)
        self.assertEqual(len(self.m.rechercher_equipement({"etat": "Prêté"})), 2)

    def test_05_filtre_par_numero_serie(self):
        res = self.m.rechercher_equipement({"numero_serie": "HP-M404"})
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["modele"], "LaserJet Pro M404")

    def test_06_filtres_combines(self):
        res = self.m.rechercher_equipement({"type": "PC", "localisation": "Bât. A"})
        self.assertEqual({r["numero_serie"] for r in res}, {"DL-7010-A01", "HP-800-A02"})

    def test_07_recherche_generique(self):
        res = self.m.rechercher_equipement({}, "dell")
        self.assertEqual(len(res), 3)  # 3 équipements Dell
        self.assertEqual(self.m.rechercher_equipement({}, "introuvable"), [])

    def test_08_tri_par_type_et_localisation(self):
        par_type = [r["type"] for r in self.m.afficher_tous("Type")]
        self.assertEqual(par_type, sorted(par_type))
        par_loc = [r["localisation"] for r in self.m.afficher_tous("Localisation")]
        self.assertEqual(par_loc, sorted(par_loc))

    def test_09_conflit_serie_a_l_ajout(self):
        with self.assertRaises(SerieExistanteError):
            self.m.ajouter_equipement(eq(serie="DL-7010-A01"))
        with self.assertRaises(SerieExistanteError):  # insensible à la casse
            self.m.ajouter_equipement(eq(serie="dl-7010-a01"))

    def test_10_conflit_serie_a_la_modification(self):
        cible = self.m.rechercher_equipement({"numero_serie": "HP-800-A02"})[0]
        with self.assertRaises(SerieExistanteError):
            self.m.modifier_equipement(cible["id"], eq(serie="DL-7010-A01"))
        # garder son propre numéro de série est autorisé
        self.assertTrue(self.m.modifier_equipement(cible["id"], eq(serie="HP-800-A02")))

    def test_11_modifier_et_supprimer(self):
        i = self.m.ajouter_equipement(eq(serie="NEW-1"))
        self.m.modifier_equipement(i, eq(serie="NEW-1", etat="En panne"))
        self.assertEqual(self.m.obtenir_equipement(i)["etat"], "En panne")
        self.assertTrue(self.m.supprimer_equipement(i))
        self.assertIsNone(self.m.obtenir_equipement(i))


class TestControleur(unittest.TestCase):
    def setUp(self):
        self.m = ParcModel(":memory:")
        charger(self.m)
        self.v = FausseVue()
        self.c = ParcController(self.m, self.v)

    def tearDown(self):
        self.m.fermer()

    def test_12_affichage_initial(self):
        self.assertEqual(len(self.v.liste), len(EQUIPEMENTS_FICTIFS))

    def test_13_ajout_ok_et_normalisation(self):
        self.v.saisie = eq(serie="  ab-123 ")
        self.assertTrue(self.c.ajouter())
        self.assertIn("Équipement ajouté.", self.v.infos)
        self.assertTrue(self.m.serie_existe("AB-123"))

    def test_14_ajout_champ_manquant(self):
        self.v.saisie = eq(marque="")
        self.assertFalse(self.c.ajouter())
        self.assertIn("Marque", self.v.erreurs[-1])

    def test_15_ajout_serie_existante(self):
        self.v.saisie = eq(serie="CS-ISR-S09")
        self.assertFalse(self.c.ajouter())
        self.assertEqual(self.v.erreurs[-1], "Numéro de série déjà existant.")
        self.assertEqual(self.m.compter(), len(EQUIPEMENTS_FICTIFS))

    def test_16_selection_remplit_formulaire(self):
        cible = self.m.rechercher_equipement({"numero_serie": "AP-MBA-C06"})[0]
        self.v.selection = cible["id"]
        self.c.selectionner()
        self.assertEqual(self.v.saisie["modele"], "MacBook Air M2")

    def test_17_modification_sans_selection(self):
        self.v.selection = None
        self.assertFalse(self.c.modifier())
        self.assertIn("Sélectionnez", self.v.erreurs[-1])

    def test_18_suppression_annulee_puis_confirmee(self):
        cible = self.m.rechercher_equipement({"numero_serie": "LG-27UL-A12"})[0]
        self.v.selection = cible["id"]
        self.v.reponse_confirmation = False
        self.assertFalse(self.c.supprimer())
        self.assertIsNotNone(self.m.obtenir_equipement(cible["id"]))
        self.v.selection = cible["id"]
        self.v.reponse_confirmation = True
        self.assertTrue(self.c.supprimer())
        self.assertIsNone(self.m.obtenir_equipement(cible["id"]))

    def test_19_recherche_depuis_formulaire(self):
        self.v.saisie = eq(type_="Imprimante", marque="", modele="", serie="", loc="", etat="")
        res = self.c.rechercher()
        self.assertEqual(len(res), 2)
        self.assertEqual(len(self.v.liste), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
