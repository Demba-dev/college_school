import tkinter as tk
from tkinter import ttk, messagebox
from views.base_frame import BaseFrame
from models.note import Note
from models.eleve import Eleve
from models.matiere import Matiere
from dialogs.add_edit_note_dialog import AddEditNoteDialog


class NoteFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)
        
    def setup_ui(self):
        """
        Configure l'interface utilisateur de la frame des notes.
        Cette méthode est appelée par BaseFrame.__init__
        """
        self.create_widgets()
        
    def create_widgets(self):
        """
        Crée les widgets de l'interface utilisateur.
        """
        ttk.Label(self, text="Gestion des Notes", font=('Arial', 18, 'bold')) \
            .pack(pady=10)
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10, fill="x")

        ttk.Button(action_frame, text="Ajouter Note", command=self.add_note).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Modifier Note", command=self.edit_note).pack(side="left", padx=5)
        ttk.Button(action_frame, text="Supprimer Note", command=self.delete_note).pack(side="left", padx=5)
 
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        search_entry = ttk.Entry(action_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side="right", padx=5)
        search_entry.insert(0, "Rechercher par élève ou matière...")
        search_entry.bind("<FocusIn>", lambda e: search_entry.delete(0, tk.END) if search_entry.get() == "Rechercher par élève ou matière..." else None)
        search_entry.bind("<FocusOut>", lambda e: search_entry.insert(0, "Rechercher par élève ou matière...") if not search_entry.get() else None)

        # Création du Treeview pour afficher les notes
        self.tree = ttk.Treeview(self, columns=("ID", "Eleve", "Matiere", "Note", "Coefficient", "Remarques"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Configuration des en-têtes de colonnes
        self.tree.heading("ID", text="ID")
        self.tree.heading("Eleve", text="Élève")
        self.tree.heading("Matiere", text="Matière")
        self.tree.heading("Note", text="Note")
        self.tree.heading("Coefficient", text="Coeff.")
        self.tree.heading("Remarques", text="Remarques")

        # Configuration des largeurs de colonnes
        self.tree.column("ID", width=50, stretch=tk.NO)
        self.tree.column("Eleve", width=150, stretch=tk.YES)
        self.tree.column("Matiere", width=120, stretch=tk.YES)
        self.tree.column("Note", width=70, stretch=tk.NO)
        self.tree.column("Coefficient", width=60, stretch=tk.NO)
        self.tree.column("Remarques", width=200, stretch=tk.YES)
        
        # Ajout d'une scrollbar
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Double-clic pour modifier une note
        self.tree.bind("<Double-1>", lambda event: self.edit_note())

    def load_data(self):
        """
        Charge les données des notes depuis la base de données.
        Cette méthode est appelée par BaseFrame.__init__
        """
        # Effacer les données existantes
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Récupérer toutes les notes avec les informations d'élève et de matière
        notes_data = self.get_notes_with_details()
        
        # Ajouter les notes au Treeview
        for note in notes_data:
            self.tree.insert("", "end", values=(
                note["numero_note"],
                f"{note['prenom_eleve']} {note['nom_eleve']}",
                note["nom_matiere"],
                note["note_valeur"],
                note["coefficient"],
                note["remarques_note"] or ""
            ))

    def get_notes_with_details(self):
        """
        Récupère toutes les notes avec les détails des élèves et des matières.
        """
        try:
            # Cette requête SQL joint les tables Note, Eleve et Matiere
            sql = """
                SELECT n.*, e.nom_eleve, e.prenom_eleve, m.discipline as nom_matiere
                FROM Note n
                JOIN Eleve e ON n.numero_eleve = e.numero_eleve
                JOIN Matiere m ON n.numero_matiere = m.numero_matiere
                ORDER BY e.nom_eleve, e.prenom_eleve, m.discipline
            """
            from db import db_manager
            return db_manager.fetch_all(sql)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la récupération des notes: {str(e)}")
            return []

    def filter_data(self, *args):
        """
        Filtre les données affichées en fonction du texte de recherche.
        """
        search_text = self.search_var.get().lower()
        if search_text == "rechercher par élève ou matière...":
            return
            
        # Effacer les données existantes
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Si le champ de recherche est vide, recharger toutes les données
        if not search_text:
            self.load_data()
            return
            
        # Récupérer toutes les notes avec les informations d'élève et de matière
        notes_data = self.get_notes_with_details()
        
        # Filtrer les notes en fonction du texte de recherche
        filtered_notes = []
        for note in notes_data:
            eleve_nom_complet = f"{note['prenom_eleve']} {note['nom_eleve']}".lower()
            matiere_nom = note["nom_matiere"].lower()
            
            if search_text in eleve_nom_complet or search_text in matiere_nom:
                filtered_notes.append(note)
        
        # Ajouter les notes filtrées au Treeview
        for note in filtered_notes:
            self.tree.insert("", "end", values=(
                note["numero_note"],
                f"{note['prenom_eleve']} {note['nom_eleve']}",
                note["nom_matiere"],
                note["note_valeur"],
                note["coefficient"],
                note["remarques_note"] or ""
            ))

    def add_note(self):
        """
        Ouvre la boîte de dialogue pour ajouter une nouvelle note.
        """
        dialog = AddEditNoteDialog(self)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Note ajoutée avec succès.")

    def edit_note(self):
        """
        Ouvre la boîte de dialogue pour modifier la note sélectionnée.
        """
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner une note à modifier.")
            return
            
        note_id = self.tree.item(selected_item[0], "values")[0]
        dialog = AddEditNoteDialog(self, note_id=note_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Note modifiée avec succès.")

    def delete_note(self):
        """
        Supprime la note sélectionnée.
        """
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner une note à supprimer.")
            return
            
        note_id = self.tree.item(selected_item[0], "values")[0]
        
        # Demander confirmation
        if not messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cette note ?"):
            return
            
        # Supprimer la note
        note = Note.get_by_id(note_id)
        if note and note.delete():
            self.load_data()
            messagebox.showinfo("Succès", "Note supprimée avec succès.")
        else:
            messagebox.showerror("Erreur", "Échec de la suppression de la note.")

  
