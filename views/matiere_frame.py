import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.matiere import Matiere
from dialogs.add_edit_matiere_dialog import AddEditMatiereDialog

class MatiereFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)

    def setup_ui(self):
        """Implémente la méthode abstraite de BaseFrame."""
        self.create_widgets()

    def create_widgets(self):
        """Crée les widgets nécessaires pour l'interface utilisateur."""

        ttk.Label(self, text="Gestion des Matières", font=('Arial', 18, 'bold')) \
            .pack(pady=10)
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10, fill="x")

        ttk.Button(action_frame, text="Ajouter Matière", command=self.add_matiere).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier Matière", command=self.edit_matiere).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer Matière", command=self.delete_matiere).pack(side="left", padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        ttk.Entry(action_frame, textvariable=self.search_var, width=30).pack(side="right", padx=5)

        self.tree = ttk.Treeview(self, columns=("ID", "Discipline", "Classe", "Enseignant"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree.heading("ID", text="ID")
        self.tree.heading("Discipline", text="Discipline")
        self.tree.heading("Classe", text="Classe")
        self.tree.heading("Enseignant", text="Enseignant")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("Discipline", width=150, stretch=tk.YES)
        self.tree.column("Classe", width=100, stretch=tk.YES)
        self.tree.column("Enseignant", width=150, stretch=tk.YES)

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<Double-1>", lambda event: self.edit_matiere())

    def load_data(self):
        self.clear_treeview()
        matieres = Matiere.get_all_with_details() # Cette méthode devra exister dans le modèle Matiere
        for matiere_data in matieres:
            classe_nom = matiere_data['nom_classe'] if matiere_data['nom_classe'] else "N/A"
            enseignant_nom = f"{matiere_data['prenom_enseignant']} {matiere_data['nom_enseignant']}" \
                             if matiere_data['prenom_enseignant'] else "N/A"
            self.tree.insert("", "end", iid=matiere_data['numero_matiere'], values=(
                matiere_data['numero_matiere'],
                matiere_data['discipline'],
                classe_nom,
                enseignant_nom
            ))
        self.filter_data()

    def filter_data(self, *args):
        search_term = self.search_var.get().strip().lower()
        self.clear_treeview()

        all_matieres = Matiere.get_all_with_details()
        for matiere_data in all_matieres:
            classe_nom = matiere_data['nom_classe'] if matiere_data['nom_classe'] else "N/A"
            enseignant_nom = f"{matiere_data['prenom_enseignant']} {matiere_data['nom_enseignant']}" \
                             if matiere_data['prenom_enseignant'] else "N/A"
            
            if (search_term in matiere_data['discipline'].lower() or
                search_term in classe_nom.lower() or
                search_term in enseignant_nom.lower()):
                self.tree.insert("", "end", iid=matiere_data['numero_matiere'], values=(
                    matiere_data['numero_matiere'],
                    matiere_data['discipline'],
                    classe_nom,
                    enseignant_nom
                ))

    def add_matiere(self):
        dialog = AddEditMatiereDialog(self.app)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Matière ajoutée.")

    def edit_matiere(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une matière à modifier.")
            return

        matiere_id = selected_item
        dialog = AddEditMatiereDialog(self.app, matiere_id=matiere_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Matière modifiée.")

    def delete_matiere(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une matière à supprimer.")
            return

        matiere_id = selected_item
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer la matière ID {matiere_id} ?"):
            matiere_to_delete = Matiere.get_by_id(matiere_id)
            if matiere_to_delete and matiere_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Matière supprimée avec succès.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de la matière.")

    def clear_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)