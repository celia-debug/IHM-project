"""
view.py — Couche VUE de l'application « Gestion du parc informatique ».

Rôle : uniquement l'affichage (widgets Tkinter) et la récupération des saisies.
La vue ne parle jamais à la base : elle transmet les actions au contrôleur.
"""

import tkinter as tk
from tkinter import ttk, messagebox

# En-têtes du tableau : (clé du dictionnaire équipement, titre, largeur)
COLONNES_TABLEAU = (
    ("type", "Type", 110),
    ("marque", "Marque", 120),
    ("modele", "Modèle", 170),
    ("numero_serie", "Série", 140),
    ("localisation", "Localisation", 190),
    ("etat", "État", 120),
)

# Couleur de fond des lignes selon l'état
COULEURS_ETAT = {
    "Opérationnel": "#e8f5e9",
    "En panne": "#fff3e0",
    "Hors service": "#ffebee",
    "Prêté": "#e3f2fd",
}


class ParcView(tk.Tk):
    """Fenêtre principale : formulaire, boutons, recherche rapide, tableau."""

    def __init__(self, types, etats, tris):
        super().__init__()
        self.title("Gestion du parc informatique")
        self.geometry("980x640")
        self.minsize(860, 560)

        self.types, self.etats, self.tris = types, etats, tris
        self.controleur = None

        self._styles()
        self._creer_entete()
        self._creer_formulaire()
        self._creer_boutons()
        self._creer_barre_recherche()
        self._creer_tableau()
        self._creer_barre_statut()

    # ------------------------------------------------------------------ #
    # Construction de l'interface
    # ------------------------------------------------------------------ #
    def _styles(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Titre.TLabel", font=("DejaVu Sans", 15, "bold"), foreground="#1f3a5f")
        style.configure("TLabelframe.Label", font=("DejaVu Sans", 10, "bold"), foreground="#1f3a5f")
        style.configure("Treeview", rowheight=24)
        style.configure("Treeview.Heading", font=("DejaVu Sans", 9, "bold"))
        style.configure("Action.TButton", padding=(10, 5))
        style.configure("Statut.TLabel", foreground="#555555")

    def _creer_entete(self):
        entete = ttk.Frame(self, padding=(12, 10, 12, 0))
        entete.pack(fill="x")
        ttk.Label(entete, text="Gestion du parc informatique", style="Titre.TLabel").pack(side="left")

    def _creer_formulaire(self):
        cadre = ttk.LabelFrame(self, text=" Fiche équipement ", padding=10)
        cadre.pack(fill="x", padx=12, pady=8)

        # Variables liées aux zones de saisie (noms repris de l'IHM abstraite)
        self.var_type = tk.StringVar()
        self.var_marque = tk.StringVar()
        self.var_modele = tk.StringVar()
        self.var_serie = tk.StringVar()
        self.var_localisation = tk.StringVar()
        self.var_etat = tk.StringVar()

        # Colonne de gauche
        ttk.Label(cadre, text="Type :").grid(row=0, column=0, sticky="w", pady=3)
        self.zone_type = ttk.Combobox(cadre, textvariable=self.var_type,
                                      values=self.types, state="readonly", width=28)
        self.zone_type.grid(row=0, column=1, sticky="ew", padx=(6, 24), pady=3)

        ttk.Label(cadre, text="Marque :").grid(row=1, column=0, sticky="w", pady=3)
        self.zone_marque = ttk.Entry(cadre, textvariable=self.var_marque, width=30)
        self.zone_marque.grid(row=1, column=1, sticky="ew", padx=(6, 24), pady=3)

        ttk.Label(cadre, text="Modèle :").grid(row=2, column=0, sticky="w", pady=3)
        self.zone_modele = ttk.Entry(cadre, textvariable=self.var_modele, width=30)
        self.zone_modele.grid(row=2, column=1, sticky="ew", padx=(6, 24), pady=3)

        # Colonne de droite
        ttk.Label(cadre, text="Numéro de série :").grid(row=0, column=2, sticky="w", pady=3)
        self.zone_numero_serie = ttk.Entry(cadre, textvariable=self.var_serie, width=30)
        self.zone_numero_serie.grid(row=0, column=3, sticky="ew", padx=6, pady=3)

        ttk.Label(cadre, text="Localisation :").grid(row=1, column=2, sticky="w", pady=3)
        self.zone_localisation = ttk.Entry(cadre, textvariable=self.var_localisation, width=30)
        self.zone_localisation.grid(row=1, column=3, sticky="ew", padx=6, pady=3)

        ttk.Label(cadre, text="État :").grid(row=2, column=2, sticky="w", pady=3)
        self.zone_etat = ttk.Combobox(cadre, textvariable=self.var_etat,
                                      values=self.etats, state="readonly", width=28)
        self.zone_etat.grid(row=2, column=3, sticky="ew", padx=6, pady=3)

        cadre.columnconfigure(1, weight=1)
        cadre.columnconfigure(3, weight=1)

    def _creer_boutons(self):
        barre = ttk.Frame(self, padding=(12, 0))
        barre.pack(fill="x")
        # Boutons placés horizontalement (noms repris de l'IHM abstraite)
        self.bouton_ajouter = ttk.Button(barre, text="Ajouter", style="Action.TButton")
        self.bouton_rechercher = ttk.Button(barre, text="Rechercher", style="Action.TButton")
        self.bouton_modifier = ttk.Button(barre, text="Modifier", style="Action.TButton")
        self.bouton_supprimer = ttk.Button(barre, text="Supprimer", style="Action.TButton")
        self.bouton_afficher_tous = ttk.Button(barre, text="Afficher tout", style="Action.TButton")
        self.bouton_effacer = ttk.Button(barre, text="Vider le formulaire", style="Action.TButton")
        self.bouton_quitter = ttk.Button(barre, text="Quitter", style="Action.TButton")

        for bouton in (self.bouton_ajouter, self.bouton_rechercher, self.bouton_modifier,
                       self.bouton_supprimer, self.bouton_afficher_tous, self.bouton_effacer):
            bouton.pack(side="left", padx=(0, 6))
        self.bouton_quitter.pack(side="right")

    def _creer_barre_recherche(self):
        barre = ttk.Frame(self, padding=(12, 10, 12, 4))
        barre.pack(fill="x")

        ttk.Label(barre, text="Recherche rapide :").pack(side="left")
        self.var_recherche = tk.StringVar()
        self.zone_recherche = ttk.Entry(barre, textvariable=self.var_recherche, width=34)
        self.zone_recherche.pack(side="left", padx=6)

        self.var_tri = tk.StringVar(value=self.tris[0])
        self.zone_tri = ttk.Combobox(barre, textvariable=self.var_tri, values=self.tris,
                                     state="readonly", width=14)
        self.zone_tri.pack(side="right")
        ttk.Label(barre, text="Trier par :").pack(side="right", padx=6)

    def _creer_tableau(self):
        cadre = ttk.Frame(self, padding=(12, 0, 12, 0))
        cadre.pack(fill="both", expand=True)

        cles = [c[0] for c in COLONNES_TABLEAU]
        self.tableau = ttk.Treeview(cadre, columns=cles, show="headings", selectmode="browse")
        for cle, titre, largeur in COLONNES_TABLEAU:
            self.tableau.heading(cle, text=titre)
            self.tableau.column(cle, width=largeur, anchor="w")

        # Scrollbar verticale (exigée par le sujet)
        defilement = ttk.Scrollbar(cadre, orient="vertical", command=self.tableau.yview)
        self.tableau.configure(yscrollcommand=defilement.set)
        self.tableau.pack(side="left", fill="both", expand=True)
        defilement.pack(side="right", fill="y")

        for etat, couleur in COULEURS_ETAT.items():
            self.tableau.tag_configure(etat, background=couleur)

    def _creer_barre_statut(self):
        self.var_statut = tk.StringVar(value="Prêt.")
        ttk.Label(self, textvariable=self.var_statut, style="Statut.TLabel",
                  padding=(12, 6)).pack(fill="x", side="bottom")

    # ------------------------------------------------------------------ #
    # Liaison avec le contrôleur
    # ------------------------------------------------------------------ #
    def set_controleur(self, controleur):
        """Associe chaque événement de l'interface à une méthode du contrôleur."""
        self.controleur = controleur
        self.bouton_ajouter.configure(command=controleur.ajouter)
        self.bouton_rechercher.configure(command=controleur.rechercher)
        self.bouton_modifier.configure(command=controleur.modifier)
        self.bouton_supprimer.configure(command=controleur.supprimer)
        self.bouton_afficher_tous.configure(command=controleur.afficher_tous)
        self.bouton_effacer.configure(command=controleur.vider)
        self.bouton_quitter.configure(command=controleur.quitter)
        self.protocol("WM_DELETE_WINDOW", controleur.quitter)

        self.tableau.bind("<<TreeviewSelect>>", lambda _e: controleur.selectionner())
        self.zone_recherche.bind("<KeyRelease>", lambda _e: controleur.recherche_rapide())
        self.zone_tri.bind("<<ComboboxSelected>>", lambda _e: controleur.afficher_tous())

    # ------------------------------------------------------------------ #
    # Méthodes demandées par le sujet
    # ------------------------------------------------------------------ #
    def get_inputs(self):
        """Renvoie le contenu du formulaire sous forme de dictionnaire."""
        return {
            "type": self.var_type.get().strip(),
            "marque": self.var_marque.get().strip(),
            "modele": self.var_modele.get().strip(),
            "numero_serie": self.var_serie.get().strip(),
            "localisation": self.var_localisation.get().strip(),
            "etat": self.var_etat.get().strip(),
        }

    def set_inputs(self, equipement):
        """Remplit le formulaire avec les données d'un équipement."""
        self.var_type.set(equipement.get("type", ""))
        self.var_marque.set(equipement.get("marque", ""))
        self.var_modele.set(equipement.get("modele", ""))
        self.var_serie.set(equipement.get("numero_serie", ""))
        self.var_localisation.set(equipement.get("localisation", ""))
        self.var_etat.set(equipement.get("etat", ""))

    def afficher_liste(self, liste):
        """Affiche une liste d'équipements dans le Treeview."""
        self.tableau.delete(*self.tableau.get_children())
        for eq in liste:
            valeurs = [eq[cle] for cle, _t, _l in COLONNES_TABLEAU]
            # l'identifiant SQLite sert d'identifiant de ligne (iid)
            self.tableau.insert("", "end", iid=str(eq["id"]), values=valeurs, tags=(eq["etat"],))

    def message_info(self, msg, titre="OK"):
        messagebox.showinfo(titre, msg, parent=self)

    def message_erreur(self, msg, titre="Erreur"):
        messagebox.showerror(titre, msg, parent=self)

    def demander_confirmation(self, msg, titre="Suppression"):
        return messagebox.askyesno(titre, msg, parent=self)

    # ------------------------------------------------------------------ #
    # Méthodes utilitaires
    # ------------------------------------------------------------------ #
    def get_selection_id(self):
        """Identifiant de l'équipement sélectionné dans le tableau (ou None)."""
        selection = self.tableau.selection()
        return int(selection[0]) if selection else None

    def selectionner_ligne(self, id_equipement):
        iid = str(id_equipement)
        if self.tableau.exists(iid):
            self.tableau.selection_set(iid)
            self.tableau.see(iid)

    def get_recherche_rapide(self):
        return self.var_recherche.get().strip()

    def get_tri(self):
        return self.var_tri.get()

    def vider_formulaire(self):
        self.set_inputs({})
        self.tableau.selection_remove(*self.tableau.selection())
        self.zone_type.focus_set()

    def set_statut(self, texte):
        self.var_statut.set(texte)
