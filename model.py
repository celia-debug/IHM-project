"""
model.py — Couche MODÈLE de l'application « Gestion du parc informatique ».

Rôle : accès aux données (base SQLite).
Règle d'architecture : ce fichier ne contient AUCUN code Tkinter.
"""

import sqlite3
from datetime import datetime

# Valeurs autorisées (utilisées par la vue pour remplir les Combobox
# et par le contrôleur pour valider la saisie).
TYPES = ["PC", "Portable", "Imprimante", "Routeur", "Écran", "Serveur", "Switch", "Scanner"]
ETATS = ["Opérationnel", "En panne", "Hors service", "Prêté"]

# Critères de tri proposés pour « Afficher tout » : libellé -> colonne SQL
TRIS = {
    "Type": "type, localisation",
    "Localisation": "localisation, type",
}

# Colonnes manipulées (ordre = ordre d'affichage dans le tableau)
COLONNES = ("type", "marque", "modele", "numero_serie", "localisation", "etat")


class SerieExistanteError(Exception):
    """Levée quand un numéro de série est déjà présent dans la base."""


class ParcModel:
    """Accès aux données des équipements stockés dans SQLite."""

    def __init__(self, chemin_bdd="parc_informatique.db"):
        self.chemin_bdd = chemin_bdd
        self.connexion = sqlite3.connect(chemin_bdd)
        self.connexion.row_factory = sqlite3.Row  # accès aux colonnes par nom
        self._creer_table()

    # ------------------------------------------------------------------ #
    # Création de la base
    # ------------------------------------------------------------------ #
    def _creer_table(self):
        self.connexion.execute(
            """
            CREATE TABLE IF NOT EXISTS equipements (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                type          TEXT NOT NULL,
                marque        TEXT NOT NULL,
                modele        TEXT NOT NULL,
                numero_serie  TEXT NOT NULL UNIQUE,
                localisation  TEXT NOT NULL,
                etat          TEXT NOT NULL,
                date_ajout    TEXT NOT NULL
            )
            """
        )
        self.connexion.commit()

    # ------------------------------------------------------------------ #
    # Outils
    # ------------------------------------------------------------------ #
    @staticmethod
    def _en_dict(lignes):
        return [dict(ligne) for ligne in lignes]

    def serie_existe(self, numero_serie, sauf_id=None):
        """Vrai si le numéro de série est déjà utilisé (hors équipement `sauf_id`)."""
        requete = "SELECT 1 FROM equipements WHERE numero_serie = ? COLLATE NOCASE"
        params = [numero_serie]
        if sauf_id is not None:
            requete += " AND id <> ?"
            params.append(sauf_id)
        return self.connexion.execute(requete, params).fetchone() is not None

    def obtenir_equipement(self, id_equipement):
        ligne = self.connexion.execute(
            "SELECT * FROM equipements WHERE id = ?", (id_equipement,)
        ).fetchone()
        return dict(ligne) if ligne else None

    # ------------------------------------------------------------------ #
    # Fonctions essentielles (CRUD)
    # ------------------------------------------------------------------ #
    def ajouter_equipement(self, equipement):
        """Insère un équipement (dict) et renvoie son identifiant."""
        if self.serie_existe(equipement["numero_serie"]):
            raise SerieExistanteError(equipement["numero_serie"])
        try:
            curseur = self.connexion.execute(
                """
                INSERT INTO equipements
                    (type, marque, modele, numero_serie, localisation, etat, date_ajout)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    equipement["type"],
                    equipement["marque"],
                    equipement["modele"],
                    equipement["numero_serie"],
                    equipement["localisation"],
                    equipement["etat"],
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )
        except sqlite3.IntegrityError as exc:  # double sécurité (contrainte UNIQUE)
            raise SerieExistanteError(equipement["numero_serie"]) from exc
        self.connexion.commit()
        return curseur.lastrowid

    def rechercher_equipement(self, criteres=None, texte_libre=""):
        """
        Recherche multicritère.
        - criteres : dict {colonne: valeur}. type / etat : égalité stricte ;
          localisation / numero_serie / marque / modele : « contient ».
        - texte_libre : filtre générique appliqué à toutes les colonnes.
        """
        criteres = criteres or {}
        conditions, params = [], []

        for colonne, valeur in criteres.items():
            if colonne not in COLONNES or not valeur:
                continue
            if colonne in ("type", "etat"):
                conditions.append(f"{colonne} = ?")
                params.append(valeur)
            else:
                conditions.append(f"{colonne} LIKE ?")
                params.append(f"%{valeur}%")

        if texte_libre:
            sous_conditions = " OR ".join(f"{c} LIKE ?" for c in COLONNES)
            conditions.append(f"({sous_conditions})")
            params.extend([f"%{texte_libre}%"] * len(COLONNES))

        requete = "SELECT * FROM equipements"
        if conditions:
            requete += " WHERE " + " AND ".join(conditions)
        requete += " ORDER BY type, localisation"
        return self._en_dict(self.connexion.execute(requete, params).fetchall())

    def modifier_equipement(self, id_equipement, equipement):
        """Met à jour l'équipement `id_equipement`. Renvoie True si une ligne a changé."""
        if self.serie_existe(equipement["numero_serie"], sauf_id=id_equipement):
            raise SerieExistanteError(equipement["numero_serie"])
        try:
            curseur = self.connexion.execute(
                """
                UPDATE equipements
                   SET type = ?, marque = ?, modele = ?, numero_serie = ?,
                       localisation = ?, etat = ?
                 WHERE id = ?
                """,
                (
                    equipement["type"],
                    equipement["marque"],
                    equipement["modele"],
                    equipement["numero_serie"],
                    equipement["localisation"],
                    equipement["etat"],
                    id_equipement,
                ),
            )
        except sqlite3.IntegrityError as exc:
            raise SerieExistanteError(equipement["numero_serie"]) from exc
        self.connexion.commit()
        return curseur.rowcount == 1

    def supprimer_equipement(self, id_equipement):
        """Supprime l'équipement. Renvoie True si une ligne a été supprimée."""
        curseur = self.connexion.execute(
            "DELETE FROM equipements WHERE id = ?", (id_equipement,)
        )
        self.connexion.commit()
        return curseur.rowcount == 1

    def afficher_tous(self, tri="Type"):
        """Renvoie tout le parc, trié par type ou par localisation."""
        ordre = TRIS.get(tri, TRIS["Type"])
        return self._en_dict(
            self.connexion.execute(f"SELECT * FROM equipements ORDER BY {ordre}").fetchall()
        )

    def compter(self):
        return self.connexion.execute("SELECT COUNT(*) FROM equipements").fetchone()[0]

    def fermer(self):
        self.connexion.close()
