import tkinter as tk
from tkinter import ttk, messagebox

from .base_frame import BaseFrame
from models.ville import Ville
from dialogs.add_edit_ville_dialog import AddEditVilleDialog

class VilleFrame(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
 

    def setup_ui(self):
        """Configure l'interface utilisateur."""
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        """Crée les widgets nécessaires pour l'interface utilisateur."""
        # Titre de la section
        ttk.Label(self, text="Gestion des Villes", font=('Arial', 18, 'bold')) \
            .pack(pady=10)

        # Frame pour les boutons d'action
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10, fill='x', padx=10)

        ttk.Button(button_frame, text="Ajouter Ville", command=self._add_ville).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Modifier Ville", command=self._edit_ville).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Supprimer Ville", command=self._delete_ville).pack(side='left', padx=5)

        # Treeview pour afficher les villes
        self.tree = ttk.Treeview(self, columns=("ID", "Nom de Ville", "Code Postal"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Nom de Ville", text="Nom de Ville")
        self.tree.heading("Code Postal", text="Code Postal")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("Nom de Ville", width=200, anchor='center')
        self.tree.column("Code Postal", width=100, anchor='center')

        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        # Barre de défilement pour le Treeview
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=scrollbar.set)

    def load_data(self):
        """Charge les données des villes depuis la BD et les affiche dans le Treeview."""
        # Effacer les données existantes
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Charger toutes les villes
        villes = Ville.get_all()
        for ville in villes:
            self.tree.insert("", "end", values=(ville.code_ville, ville.nom_ville, ville.code_postal))

    def _add_ville(self):
        """Ouvre le dialogue pour ajouter une nouvelle ville."""
        AddEditVilleDialog(self.controller, refresh_callback=self.refresh_data)

    def _edit_ville(self):
        """Ouvre le dialogue pour modifier la ville sélectionnée."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une ville à modifier.")
            return

        ville_id = self.tree.item(selected_item, "values")[0]
        AddEditVilleDialog(self.controller, ville_id=ville_id, refresh_callback=self.refresh_data)

    def _delete_ville(self):
        """Supprime la ville sélectionnée."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une ville à supprimer.")
            return

        ville_id = self.tree.item(selected_item, "values")[0]
        nom_ville = self.tree.item(selected_item, "values")[1]

        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer la ville '{nom_ville}' (ID: {ville_id}) ?\n"
                                             "Cela peut entraîner la suppression de familles ou enseignants liés.",
                               icon='warning'):
            try:
                ville_to_delete = Ville.get_by_id(ville_id)
                if ville_to_delete:
                    ville_to_delete.delete()
                    messagebox.showinfo("Succès", f"Ville '{nom_ville}' supprimée.")
                    self.refresh_data()
                else:
                    messagebox.showerror("Erreur", "Ville non trouvée dans la base de données.")
            except Exception as e:
                # Gérer les erreurs de clé étrangère ici (si des familles ou enseignants sont liés)
                messagebox.showerror("Erreur de suppression",
                                     f"Impossible de supprimer la ville '{nom_ville}'.\n"
                                     f"Assurez-vous qu'aucune famille ou enseignant n'y est lié.\n"
                                     f"Détails : {e}")