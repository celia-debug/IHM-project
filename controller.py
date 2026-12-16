"""
controller.py — Couche CONTRÔLEUR de l'application « Gestion du parc informatique ».

Rôle :
  - valider les saisies (champs obligatoires, numéro de série unique) ;
  - récupérer les données de la vue et les transmettre au modèle ;
  - mettre à jour la vue avec les résultats du modèle.
Le contrôleur n'importe pas Tkinter : il ne passe que par les méthodes de la vue.
"""

import re

from model import TYPES, ETATS, SerieExistanteError

LIBELLES = {
    "type": "Type",
    "marque": "Marque",
    "modele": "Modèle",
    "numero_serie": "Numéro de série",
    "localisation": "Localisation",
    "etat": "État",
}

# Lettres, chiffres, tirets, points, barres obliques ; 3 à 30 caractères
FORMAT_SERIE = re.compile(r"^[A-Z0-9][A-Z0-9\-_./]{2,29}$")


class ParcController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.view.set_controleur(self)
        self.afficher_tous()

    # ------------------------------------------------------------------ #
    # Validation
    # ------------------------------------------------------------------ #
    @staticmethod
    def normaliser(equipement):
        """Numéro de série en majuscules, sans espaces superflus."""
        equipement = dict(equipement)
        equipement["numero_serie"] = equipement.get("numero_serie", "").strip().upper()
        return equipement

    def valider(self, equipement, id_courant=None):
        """Renvoie un message d'erreur, ou None si la saisie est valide."""
        manquants = [LIBELLES[c] for c in LIBELLES if not equipement.get(c)]
        if manquants:
            return "Champ(s) obligatoire(s) manquant(s) :\n- " + "\n- ".join(manquants)
        if equipement["type"] not in TYPES:
            return f"Type inconnu : {equipement['type']}"
        if equipement["etat"] not in ETATS:
            return f"État inconnu : {equipement['etat']}"
        if not FORMAT_SERIE.match(equipement["numero_serie"]):
            return ("Numéro de série invalide : 3 à 30 caractères "
                    "(lettres, chiffres, - _ . /).")
        if self.model.serie_existe(equipement["numero_serie"], sauf_id=id_courant):
            return "Numéro de série déjà existant."
        return None

    # ------------------------------------------------------------------ #
    # Tâche 1 — Ajouter
    # ------------------------------------------------------------------ #
    def ajouter(self):
        equipement = self.normaliser(self.view.get_inputs())
        erreur = self.valider(equipement)
        if erreur:
            self.view.message_erreur(erreur)
            return False
        try:
            nouvel_id = self.model.ajouter_equipement(equipement)
        except SerieExistanteError:
            self.view.message_erreur("Numéro de série déjà existant.")
            return False
        self.afficher_tous()
        self.view.selectionner_ligne(nouvel_id)
        self.view.message_info("Équipement ajouté.")
        return True

    # ------------------------------------------------------------------ #
    # Tâche 2 — Rechercher
    # ------------------------------------------------------------------ #
    def rechercher(self):
        """Recherche avec les champs remplis du formulaire + la recherche rapide."""
        criteres = self.normaliser(self.view.get_inputs())
        criteres = {k: v for k, v in criteres.items() if v}
        texte = self.view.get_recherche_rapide()
        if not criteres and not texte:
            self.afficher_tous()
            self.view.set_statut("Aucun critère saisi : tout le parc est affiché.")
            return self.model.afficher_tous(self.view.get_tri())

        resultats = self.model.rechercher_equipement(criteres, texte)
        self.view.afficher_liste(resultats)
        description = ", ".join(f"{LIBELLES[k]} = {v}" for k, v in criteres.items())
        if texte:
            description += (", " if description else "") + f"texte « {texte} »"
        self.view.set_statut(f"{len(resultats)} résultat(s) — {description}")
        if not resultats:
            self.view.message_info("Aucun équipement ne correspond à la recherche.", "Recherche")
        return resultats

    def recherche_rapide(self):
        """Filtrage instantané pendant la frappe (champ de recherche générique)."""
        texte = self.view.get_recherche_rapide()
        resultats = self.model.rechercher_equipement({}, texte)
        self.view.afficher_liste(resultats)
        self.view.set_statut(f"{len(resultats)} équipement(s) affiché(s) — filtre « {texte} »"
                             if texte else f"{len(resultats)} équipement(s) dans le parc.")
        return resultats

    # ------------------------------------------------------------------ #
    # Sélection dans le tableau -> formulaire rempli automatiquement
    # ------------------------------------------------------------------ #
    def selectionner(self):
        id_equipement = self.view.get_selection_id()
        if id_equipement is None:
            return
        equipement = self.model.obtenir_equipement(id_equipement)
        if equipement:
            self.view.set_inputs(equipement)
            self.view.set_statut(f"Sélection : {equipement['type']} {equipement['marque']} "
                                 f"{equipement['modele']} (série {equipement['numero_serie']})")

    # ------------------------------------------------------------------ #
    # Tâche 3 — Modifier
    # ------------------------------------------------------------------ #
    def modifier(self):
        id_equipement = self.view.get_selection_id()
        if id_equipement is None:
            self.view.message_erreur("Sélectionnez d'abord un équipement dans la liste.")
            return False
        equipement = self.normaliser(self.view.get_inputs())
        erreur = self.valider(equipement, id_courant=id_equipement)
        if erreur:
            self.view.message_erreur(erreur)
            return False
        try:
            self.model.modifier_equipement(id_equipement, equipement)
        except SerieExistanteError:
            self.view.message_erreur("Numéro de série déjà existant.")
            return False
        self.afficher_tous()
        self.view.selectionner_ligne(id_equipement)
        self.view.message_info("Équipement modifié.")
        return True

    # ------------------------------------------------------------------ #
    # Tâche 4 — Supprimer
    # ------------------------------------------------------------------ #
    def supprimer(self):
        id_equipement = self.view.get_selection_id()
        if id_equipement is None:
            self.view.message_erreur("Sélectionnez d'abord un équipement dans la liste.")
            return False
        eq = self.model.obtenir_equipement(id_equipement)
        if not self.view.demander_confirmation(
            f"Confirmer la suppression ?\n\n{eq['type']} {eq['marque']} {eq['modele']}\n"
            f"Série : {eq['numero_serie']}"
        ):
            self.view.set_statut("Suppression annulée.")
            return False
        self.model.supprimer_equipement(id_equipement)
        self.view.vider_formulaire()
        self.afficher_tous()
        self.view.message_info("Équipement supprimé.")
        return True

    # ------------------------------------------------------------------ #
    # Tâche 5 — Afficher tout
    # ------------------------------------------------------------------ #
    def afficher_tous(self):
        tri = self.view.get_tri()
        liste = self.model.afficher_tous(tri)
        self.view.afficher_liste(liste)
        self.view.set_statut(f"{len(liste)} équipement(s) dans le parc — tri par {tri.lower()}.")
        return liste

    def vider(self):
        self.view.vider_formulaire()
        self.view.set_statut("Formulaire vidé.")

    # ------------------------------------------------------------------ #
    # Tâche 6 — Quitter
    # ------------------------------------------------------------------ #
    def quitter(self):
        if self.view.demander_confirmation("Voulez-vous quitter l'application ?", "Quitter"):
            self.model.fermer()
            self.view.destroy()
