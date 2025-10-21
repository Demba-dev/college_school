import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.enseignant import Enseignant
from dialogs.add_edit_enseignant_dialog import AddEditEnseignantDialog


class EnseignantFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app  # Store the app instance before calling super().__init__
        super().__init__(parent, app)
        

    def setup_ui(self):
        """Implémente la méthode abstraite de BaseFrame."""
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Crée les widgets nécessaires pour l'interface utilisateur."""

        ttk.Label(self, text="Gestion des Enseignants", font=('Arial', 18, 'bold')) \
            .pack(pady=10)
        # Frame pour les boutons d'action
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10, fill="x")

        ttk.Button(action_frame, text="Ajouter Enseignant", command=self.add_enseignant).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier Enseignant", command=self.edit_enseignant).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer Enseignant", command=self.delete_enseignant).pack(side="left", padx=5)
     
        
        # Champ de recherche
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        ttk.Entry(action_frame, textvariable=self.search_var, width=30).pack(side="right", padx=5)

        # Treeview pour afficher les enseignants
        self.tree = ttk.Treeview(self, columns=("ID", "Prenom", "Nom", "Adresse", "Ville", "Telephone", "Email"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Configuration des colonnes
        self.tree.heading("ID", text="ID")
        self.tree.heading("Prenom", text="Prénom")
        self.tree.heading("Nom", text="Nom")
        self.tree.heading("Adresse", text="Adresse")
        self.tree.heading("Ville", text="Ville")
        self.tree.heading("Telephone", text="Téléphone")
        self.tree.heading("Email", text="Email")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("Prenom", width=100, stretch=tk.YES)
        self.tree.column("Nom", width=100, stretch=tk.YES)
        self.tree.column("Adresse", width=150, stretch=tk.YES)
        self.tree.column("Ville", width=80, stretch=tk.YES)
        self.tree.column("Telephone", width=100, stretch=tk.YES)
        self.tree.column("Email", width=150, stretch=tk.YES)

        # Scrollbar pour le Treeview
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Liaison du double-clic pour éditer
        self.tree.bind("<Double-1>", lambda event: self.edit_enseignant())

    def load_data(self):
        """Charge les données des enseignants dans le Treeview."""
        self.clear_treeview() # Utilise la méthode utilitaire pour vider

        enseignants = Enseignant.get_all_with_ville_nom()
        
        for enseignant_data in enseignants:
            self.tree.insert("", "end", iid=enseignant_data['numero_enseignant'], values=(
                enseignant_data['numero_enseignant'],
                enseignant_data['prenom_enseignant'],
                enseignant_data['nom_enseignant'],
                enseignant_data['adresse'],
                enseignant_data['nom_ville'],
                enseignant_data['telephone'],
                enseignant_data['email']
            ))
        self.filter_data() # Applique le filtre après le rechargement

    def filter_data(self, *args):
        """Filtre les données affichées dans le Treeview en fonction du terme de recherche."""
        search_term = self.search_var.get().strip().lower()
        
        # Effacer l'affichage actuel du Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Recharger toutes les données et appliquer le filtre
        all_enseignants = Enseignant.get_all_with_ville_nom()
        for enseignant_data in all_enseignants:
            if (search_term in enseignant_data['prenom_enseignant'].lower() or
                search_term in enseignant_data['nom_enseignant'].lower() or
                search_term in str(enseignant_data['email']).lower() or
                search_term in str(enseignant_data['nom_ville']).lower()):
                self.tree.insert("", "end", iid=enseignant_data['numero_enseignant'], values=(
                    enseignant_data['numero_enseignant'],
                    enseignant_data['prenom_enseignant'],
                    enseignant_data['nom_enseignant'],
                    enseignant_data['adresse'],
                    enseignant_data['nom_ville'],
                    enseignant_data['telephone'],
                    enseignant_data['email']
                ))

    def add_enseignant(self):
        """Ouvre le dialogue pour ajouter un nouvel enseignant."""
        dialog = AddEditEnseignantDialog(self.app)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Enseignant ajouté.")

    def edit_enseignant(self):
        """Ouvre le dialogue pour modifier l'enseignant sélectionné."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un enseignant à modifier.")
            return

        enseignant_id = selected_item
        dialog = AddEditEnseignantDialog(self.app, enseignant_id=enseignant_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Enseignant modifié.")

    def delete_enseignant(self):
        """Supprime l'enseignant sélectionné."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un enseignant à supprimer.")
            return

        enseignant_id = selected_item
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer l'enseignant ID {enseignant_id} ?"):
            enseignant_to_delete = Enseignant.get_by_id(enseignant_id)
            if enseignant_to_delete and enseignant_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Enseignant supprimé avec succès.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de l'enseignant.")



    def clear_treeview(self):
        """Vide le contenu du Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
