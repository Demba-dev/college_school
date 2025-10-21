import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.eleve import Eleve
from models.classe import Classe
from models.classe_eleve import ClasseEleve
from dialogs.add_edit_eleve_dialog import AddEditEleveDialog

class EleveFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)

    def setup_ui(self):
        """Configure les widgets spécifiques à la frame des élèves."""
        self.create_widgets()

    def create_widgets(self):
        """Crée les widgets avec une disposition en deux panneaux."""
        main_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = ttk.Frame(main_pane, padding=5)
        main_pane.add(left_frame, weight=2)
        self._create_eleve_list_widgets(left_frame)

        right_frame = ttk.Frame(main_pane, padding=5)
        main_pane.add(right_frame, weight=1)
        self._create_inscription_widgets(right_frame)

    def _create_eleve_list_widgets(self, parent):
        """Crée les widgets pour la liste des élèves."""
        ttk.Label(parent, text="Gestion des Élèves", font=('Arial', 18, 'bold')).pack(pady=10)
        
        action_frame = ttk.Frame(parent)
        action_frame.pack(pady=10, fill="x")

        ttk.Button(action_frame, text="Ajouter", command=self.add_eleve).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier", command=self.edit_eleve).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer", command=self.delete_eleve).pack(side="left", padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        ttk.Entry(action_frame, textvariable=self.search_var, width=30).pack(side="right", padx=5)

        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Nom", "Prenom", "DateNaissance", "Famille"), show="headings")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.heading("ID", text="ID")
        self.tree.heading("Nom", text="Nom")
        self.tree.heading("Prenom", text="Prénom")
        self.tree.heading("DateNaissance", text="Naissance")
        self.tree.heading("Famille", text="Famille")

        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("Nom", width=120)
        self.tree.column("Prenom", width=120)
        self.tree.column("DateNaissance", width=100)
        self.tree.column("Famille", width=150)

        self.tree.bind("<Double-1>", lambda event: self.edit_eleve())
        self.tree.bind("<<TreeviewSelect>>", self.on_eleve_selected)

    def _create_inscription_widgets(self, parent):
        """Crée les widgets pour la gestion des inscriptions."""
        ttk.Label(parent, text="Inscriptions", font=('Arial', 16, 'bold')).pack(pady=10)
        
        self.selected_eleve_label = ttk.Label(parent, text="Aucun élève sélectionné", font=('Arial', 10, 'italic'))
        self.selected_eleve_label.pack(pady=(0, 10))

        inscriptions_frame = ttk.LabelFrame(parent, text="Classes inscrites", padding=10)
        inscriptions_frame.pack(fill="both", expand=True, pady=5)

        self.inscriptions_tree = ttk.Treeview(inscriptions_frame, columns=("ID", "Nom", "Annee"), show="headings")
        self.inscriptions_tree.pack(fill="both", expand=True)
        self.inscriptions_tree.heading("ID", text="ID")
        self.inscriptions_tree.heading("Nom", text="Nom de la Classe")
        self.inscriptions_tree.heading("Annee", text="Année Scolaire")
        self.inscriptions_tree.column("ID", width=40, stretch=tk.NO)

        add_inscription_frame = ttk.LabelFrame(parent, text="Inscrire à une classe", padding=10)
        add_inscription_frame.pack(fill="x", pady=10)

        ttk.Label(add_inscription_frame, text="Classe:").pack(side="left", padx=5)
        self.classe_combo = ttk.Combobox(add_inscription_frame, state="readonly")
        self.classe_combo.pack(side="left", fill="x", expand=True, padx=5)

        inscrire_btn = ttk.Button(add_inscription_frame, text="Inscrire", command=self.inscrire_eleve)
        inscrire_btn.pack(side="left", padx=5)

        desinscrire_btn = ttk.Button(parent, text="Désinscrire de la classe sélectionnée", command=self.desinscrire_eleve)
        desinscrire_btn.pack(pady=5)

    def load_data(self):
        """Charge toutes les données nécessaires pour la frame."""
        self.clear_treeview()
        self.all_eleves_data = Eleve.get_all_with_famille_and_ville()
        self.filter_data()
        
        classes = Classe.get_all()
        self.classes_map = {f"{c.nom_classe} ({c.annee_scolaire})": c.numero_classe for c in classes}
        self.classe_combo['values'] = sorted(self.classes_map.keys())
        
        self.clear_inscription_view()

    def on_eleve_selected(self, event=None):
        """Met à jour le panneau d'inscription quand un élève est sélectionné."""
        selected_item = self.tree.focus()
        if not selected_item:
            self.clear_inscription_view()
            return

        eleve_id = int(selected_item)
        eleve_data = self.tree.item(selected_item)['values']
        nom_complet = f"{eleve_data[2]} {eleve_data[1]}"
        self.selected_eleve_label.config(text=f"Élève: {nom_complet} (ID: {eleve_id})")

        for item in self.inscriptions_tree.get_children():
            self.inscriptions_tree.delete(item)
        
        classes_inscrites = ClasseEleve.get_classes_by_eleve(eleve_id)
        for classe in classes_inscrites:
            self.inscriptions_tree.insert("", "end", iid=classe.numero_classe, values=(
                classe.numero_classe, classe.nom_classe, classe.annee_scolaire
            ))

    def clear_inscription_view(self):
        """Réinitialise la vue du panneau d'inscription."""
        self.selected_eleve_label.config(text="Aucun élève sélectionné")
        for item in self.inscriptions_tree.get_children():
            self.inscriptions_tree.delete(item)
        self.classe_combo.set('')

    def inscrire_eleve(self):
        """Inscrit l'élève sélectionné à la classe choisie."""
        selected_eleve_item = self.tree.focus()
        if not selected_eleve_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un élève.")
            return

        selected_classe_name = self.classe_combo.get()
        if not selected_classe_name:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une classe.")
            return

        eleve_id = int(selected_eleve_item)
        classe_id = self.classes_map[selected_classe_name]

        if ClasseEleve.is_eleve_in_classe(classe_id, eleve_id):
            messagebox.showinfo("Information", "Cet élève est déjà inscrit à cette classe.")
            return

        inscription = ClasseEleve(numero_classe=classe_id, numero_eleve=eleve_id)
        if inscription.save():
            messagebox.showinfo("Succès", "Élève inscrit avec succès.")
            self.on_eleve_selected()
        else:
            messagebox.showerror("Erreur", "Échec de l'inscription.")

    def desinscrire_eleve(self):
        """Désinscrit l'élève de la classe sélectionnée."""
        selected_eleve_item = self.tree.focus()
        if not selected_eleve_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un élève.")
            return
            
        selected_inscription_item = self.inscriptions_tree.focus()
        if not selected_inscription_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une classe à désinscrire.")
            return

        eleve_id = int(selected_eleve_item)
        classe_id = int(selected_inscription_item)

        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir désinscrire cet élève de la classe ?"):
            inscription = ClasseEleve(numero_classe=classe_id, numero_eleve=eleve_id)
            if inscription.delete():
                messagebox.showinfo("Succès", "Élève désinscrit avec succès.")
                self.on_eleve_selected()
            else:
                messagebox.showerror("Erreur", "Échec de la désinscription.")

    def _build_famille_display(self, eleve_data):
        """Construit l'affichage de la famille."""
        try:
            nom_responsable = eleve_data['nom_responsable'] or ""
            nom_ville = eleve_data['nom_ville'] or ""
        except (KeyError, TypeError):
            return ""
        
        if nom_responsable and nom_ville:
            return f"{nom_responsable} ({nom_ville})"
        return nom_responsable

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
        """Filtre les données affichées dans le Treeview."""
        search_term = self.search_var.get().strip().lower()
        self.clear_treeview()

        for eleve_data in self.all_eleves_data:
            famille_display = self._build_famille_display(eleve_data)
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

        eleve_id = int(selected_item)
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

        eleve_id = int(selected_item)
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer l'élève ID {eleve_id} ?"):
            eleve_to_delete = Eleve.get_by_id(eleve_id)
            if eleve_to_delete and eleve_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Élève supprimé.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression.")

    def clear_treeview(self):
        """Vide le contenu du Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)
