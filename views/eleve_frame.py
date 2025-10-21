import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.eleve import Eleve
from dialogs.add_edit_eleve_dialog import AddEditEleveDialog

class EleveFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app  # Store the app instance before calling super().__init__
        super().__init__(parent, app)
        # Remove duplicate calls to create_widgets and load_data
        # as they're already called by the parent class via setup_ui and load_data

    def setup_ui(self):
        """
        Implémente la méthode abstraite de BaseFrame.
        Configure les widgets spécifiques à la frame des élèves.
        """
        self.create_widgets()

    def create_widgets(self):
        """Crée les widgets nécessaires pour l'interface utilisateur."""
        ttk.Label(self, text="Gestion des Élèves", font=('Arial', 18, 'bold')) \
            .pack(pady=10)
        # Frame pour les boutons d'action
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10, fill="x")

        ttk.Button(action_frame, text="Ajouter Élève", command=self.add_eleve).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier Élève", command=self.edit_eleve).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer Élève", command=self.delete_eleve).pack(side="left", padx=5)
        
        # Champ de recherche
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        # Removed placeholder argument as it's not universally supported
        ttk.Entry(action_frame, textvariable=self.search_var, width=30).pack(side="right", padx=5)

        # Treeview pour afficher les élèves
        self.tree = ttk.Treeview(self, columns=("ID", "Nom", "Prenom", "DateNaissance", "Famille"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Configuration des colonnes
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nom", text="Nom Élève")
        self.tree.heading("Prenom", text="Prénom Élève")
        self.tree.heading("DateNaissance", text="Date de Naissance")
        self.tree.heading("Famille", text="Famille")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("Nom", width=120, stretch=tk.YES)
        self.tree.column("Prenom", width=120, stretch=tk.YES)
        self.tree.column("DateNaissance", width=120, stretch=tk.YES)
        self.tree.column("Famille", width=150, stretch=tk.YES)

        # Scrollbar pour le Treeview
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Liaison du double-clic pour éditer
        self.tree.bind("<Double-1>", lambda event: self.edit_eleve())

    def load_data(self):
        """Charge les données des élèves dans le Treeview."""
        self.clear_treeview()
        # Stockage des données pour éviter rechargement lors du filtrage
        self.all_eleves_data = Eleve.get_all_with_famille_and_ville()
        self.filter_data()  # Only call this once

    def _build_famille_display(self, eleve_data):
        """Construit l'affichage de la famille avec protection null."""
        # Use square bracket notation with try/except for sqlite3.Row objects
        try:
            nom_responsable = eleve_data['nom_responsable'] if eleve_data['nom_responsable'] is not None else ""
            nom_ville = eleve_data['nom_ville'] if eleve_data['nom_ville'] is not None else ""
        except (KeyError, TypeError):
            # Fallback if the keys don't exist or if eleve_data is not a Row-like object
            return ""
        
        if nom_responsable and nom_ville:
            return f"{nom_responsable} ({nom_ville})"
        elif nom_responsable:
            return nom_responsable
        else:
            return ""

    def _insert_eleve_row(self, eleve_data):
        """Insère une ligne élève dans le Treeview."""
        famille_display = self._build_famille_display(eleve_data)
        self.tree.insert("", "end", iid=eleve_data['numero_eleve'], values=(
            eleve_data['numero_eleve'],
            eleve_data['nom_eleve'],
            eleve_data['prenom_eleve'],
            eleve_data['date_de_naissance'],
            famille_display
        ))

    def filter_data(self, *args):
        """Filtre les données affichées dans le Treeview sans recharger la BD."""
        search_term = self.search_var.get().strip().lower()
        self.clear_treeview()

        for eleve_data in self.all_eleves_data:
            famille_display = self._build_famille_display(eleve_data)
            # Filtrage sur les champs pertinents
            if (search_term in eleve_data['nom_eleve'].lower() or
                search_term in eleve_data['prenom_eleve'].lower() or
                search_term in famille_display.lower()):
                self._insert_eleve_row(eleve_data)

    def add_eleve(self):
        """Ouvre le dialogue pour ajouter un nouvel élève."""
        dialog = AddEditEleveDialog(self.app)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Élève ajouté.")

    def edit_eleve(self):
        """Ouvre le dialogue pour modifier l'élève sélectionné."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un élève à modifier.")
            return

        # Corrected access to iid
        eleve_id = selected_item 
        dialog = AddEditEleveDialog(self.app, eleve_id=eleve_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Élève modifié.")

    def delete_eleve(self):
        """Supprime l'élève sélectionné."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un élève à supprimer.")
            return

        # Corrected access to iid
        eleve_id = selected_item
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer l'élève ID {eleve_id} ?"):
            eleve_to_delete = Eleve.get_by_id(eleve_id)
            if eleve_to_delete and eleve_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Élève supprimé avec succès.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de l'élève.")

    def clear_treeview(self):
        """Vide le contenu du Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
