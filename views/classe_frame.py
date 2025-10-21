import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.classe import Classe
from dialogs.add_edit_classe_dialog import AddEditClasseDialog


class ClasseFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app  # Store the app instance before calling super().__init__
        super().__init__(parent, app)
        
    def setup_ui(self):
        """Implémente la méthode abstraite de BaseFrame."""
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Crée les widgets nécessaires pour l'interface utilisateur."""
        ttk.Label(self, text="Gestion des Classes", font=('Arial', 18, 'bold')) \
            .pack(pady=10)
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10, fill="x")

        ttk.Button(action_frame, text="Ajouter Classe", command=self.add_classe).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier Classe", command=self.edit_classe).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer Classe", command=self.delete_classe).pack(side="left", padx=5)
   
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        ttk.Entry(action_frame, textvariable=self.search_var, width=30).pack(side="right", padx=5)

        self.tree = ttk.Treeview(self, columns=("ID", "NomClasse", "AnneeScolaire", "Remarques"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree.heading("ID", text="ID")
        self.tree.heading("NomClasse", text="Nom de la Classe")
        self.tree.heading("AnneeScolaire", text="Année Scolaire")
        self.tree.heading("Remarques", text="Remarques")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("NomClasse", width=150, stretch=tk.YES)
        self.tree.column("AnneeScolaire", width=100, stretch=tk.YES)
        self.tree.column("Remarques", width=250, stretch=tk.YES)

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<Double-1>", lambda event: self.edit_classe())

    def load_data(self):
        self.clear_treeview()
        classes = Classe.get_all()
        for classe in classes:
            self.tree.insert("", "end", iid=classe.numero_classe, values=(
                classe.numero_classe,
                classe.nom_classe,
                classe.annee_scolaire,
                classe.remarques_classe
            ))
        self.filter_data()

    def filter_data(self, *args):
        search_term = self.search_var.get().strip().lower()
        self.clear_treeview()

        all_classes = Classe.get_all()
        for classe in all_classes:
            if (search_term in classe.nom_classe.lower() or
                search_term in str(classe.annee_scolaire).lower() or
                search_term in str(classe.remarques_classe).lower()):
                self.tree.insert("", "end", iid=classe.numero_classe, values=(
                    classe.numero_classe,
                    classe.nom_classe,
                    classe.annee_scolaire,
                    classe.remarques_classe
                ))

    def add_classe(self):
        """Ouvre le dialogue pour ajouter une nouvelle classe."""
        dialog = AddEditClasseDialog(self.app)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Classe ajoutée.")

    def edit_classe(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une classe à modifier.")
            return

        classe_id = selected_item
        dialog = AddEditClasseDialog(self.app, classe_id=classe_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Classe modifiée.")

    def delete_classe(self):
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une classe à supprimer.")
            return

        classe_id = selected_item
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer la classe ID {classe_id} ?"):
            classe_to_delete = Classe.get_by_id(classe_id)
            if classe_to_delete and classe_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Classe supprimée avec succès.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de la classe.")


    def clear_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
