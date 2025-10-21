import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.famille import Famille
from dialogs.add_edit_famille_dialog import AddEditFamilleDialog

class FamilleFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)

    def setup_ui(self):
        """Configure les widgets spécifiques à la frame des familles."""
        self.create_widgets()

    def create_widgets(self):
        """Crée les widgets nécessaires pour l'interface utilisateur."""
        ttk.Label(self, text="Gestion des Familles", font=('Arial', 18, 'bold')).pack(pady=10)
        
        # Frame pour les boutons d'action et la recherche
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10, fill="x", padx=10)

        ttk.Button(action_frame, text="Ajouter Famille", command=self.add_famille).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier Famille", command=self.edit_famille).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer Famille", command=self.delete_famille).pack(side="left", padx=5)
        
        # Champ de recherche
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        ttk.Entry(action_frame, textvariable=self.search_var, width=30).pack(side="right", padx=5)

        # Treeview pour afficher les familles
        self.tree = ttk.Treeview(self, columns=("ID", "NomResp", "PrenomResp", "Adresse", "Ville", "Telephone"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Configuration des colonnes
        self.tree.heading("ID", text="ID")
        self.tree.heading("NomResp", text="Nom Responsable")
        self.tree.heading("PrenomResp", text="Prénom Responsable")
        self.tree.heading("Adresse", text="Adresse")
        self.tree.heading("Ville", text="Ville")
        self.tree.heading("Telephone", text="Téléphone")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("NomResp", width=150)
        self.tree.column("PrenomResp", width=150)
        self.tree.column("Adresse", width=200)
        self.tree.column("Ville", width=120)
        self.tree.column("Telephone", width=120)

        # Scrollbar pour le Treeview
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Liaison du double-clic pour éditer
        self.tree.bind("<Double-1>", lambda event: self.edit_famille())

    def load_data(self):
        """Charge les données des familles dans le Treeview."""
        self.clear_treeview()
        # Stockage des données pour éviter rechargement lors du filtrage
        self.all_familles_data = Famille.get_all_with_ville_nom()
        self.filter_data()

    def _insert_famille_row(self, famille_data):
        """Insère une ligne famille dans le Treeview."""
        self.tree.insert("", "end", iid=famille_data['numero_famille'], values=(
            famille_data['numero_famille'],
            famille_data['nom_responsable'],
            famille_data['prenom_responsable'],
            famille_data['adresse'],
            famille_data['nom_ville'] if famille_data['nom_ville'] else "",
            famille_data['telephone']
        ))

    def filter_data(self, *args):
        """Filtre les données affichées dans le Treeview sans recharger la BD."""
        search_term = self.search_var.get().strip().lower()
        self.clear_treeview()

        if not hasattr(self, 'all_familles_data'):
            return

        for famille_data in self.all_familles_data:
            nom_ville = famille_data['nom_ville'].lower() if famille_data['nom_ville'] else ""
            # Filtrage sur les champs pertinents
            if (search_term in famille_data['nom_responsable'].lower() or
                search_term in famille_data['prenom_responsable'].lower() or
                search_term in nom_ville):
                self._insert_famille_row(famille_data)

    def add_famille(self):
        """Ouvre le dialogue pour ajouter une nouvelle famille."""
        dialog = AddEditFamilleDialog(self.app)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Famille ajoutée.")

    def edit_famille(self):
        """Ouvre le dialogue pour modifier la famille sélectionnée."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une famille à modifier.")
            return

        famille_id = selected_item
        dialog = AddEditFamilleDialog(self.app, famille_id=famille_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Famille modifiée.")

    def delete_famille(self):
        """Supprime la famille sélectionnée."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une famille à supprimer.")
            return

        famille_id = selected_item
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer la famille ID {famille_id} ?"):
            famille_to_delete = Famille.get_by_id(famille_id)
            if famille_to_delete and famille_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Famille supprimée avec succès.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de la famille.")

    def clear_treeview(self):
        """Vide le contenu du Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
