import tkinter as tk
from tkinter import ttk, messagebox
from .base_frame import BaseFrame
from models.matiere import Matiere
from models.classe import Classe
from models.eleve import Eleve
from models.note import Note
from models.enseignant import Enseignant
from models.classe_eleve import ClasseEleve

class AttributionNoteFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        self.selected_matiere_id = tk.StringVar()
        self.matieres_map = {}
        self.eleves_map = {}
        super().__init__(parent, app)
        self.load_data()

    def setup_ui(self):
        """Configure l'interface utilisateur moderne"""
        self.configure(style='Content.TFrame')
        self.create_widgets()

    def create_widgets(self):
        """Crée les widgets principaux en appelant des méthodes de construction dédiées."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._create_header()
        
        main_frame = self._create_main_frame()
        self._create_selection_section(main_frame)
        self._create_notes_section(main_frame)
        self._create_form_section(main_frame)

    def _create_header(self):
        """Crée la section d'en-tête avec le titre et le sous-titre."""
        title_label = ttk.Label(self, text="Attribution des Notes", style='Title.TLabel')
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

    def _create_main_frame(self):
        """Crée et retourne le frame principal qui contiendra les autres sections."""
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        return main_frame

    def _create_selection_section(self, parent):
        """Crée la section de sélection de la matière."""
        ttk.Label(parent, text="Choisir une matière:", style='Form.TLabel').grid(row=0, column=0, sticky="w", pady=5)
        self.matiere_combo = ttk.Combobox(parent, textvariable=self.selected_matiere_id, state="readonly")
        self.matiere_combo.grid(row=0, column=1, sticky="ew", pady=5)
        self.matiere_combo.bind("<<ComboboxSelected>>", self.on_matiere_selected)
        
        self.info_classe_label = ttk.Label(parent, text="Classe: - | Année: -", style='Form.TLabel')
        self.info_classe_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=5)

    def _create_notes_section(self, parent):
        """Crée la section affichant les notes existantes dans un Treeview."""
        notebook = ttk.Notebook(parent)
        notebook.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=10)

        notes_frame = ttk.Frame(notebook, padding="10")
        notebook.add(notes_frame, text="Notes")
        notes_frame.columnconfigure(0, weight=1)
        notes_frame.rowconfigure(0, weight=1)

        self.notes_tree = ttk.Treeview(notes_frame, columns=("eleve", "note", "coefficient", "remarques"), show="headings", height=10)
        
        columns_config = [
            ("eleve", "Élève", 200), ("note", "Note", 100),
            ("coefficient", "Coefficient", 100), ("remarques", "Remarques", 300)
        ]
        
        for col_id, heading, width in columns_config:
            self.notes_tree.heading(col_id, text=heading, anchor=tk.W)
            self.notes_tree.column(col_id, width=width, minwidth=width-20)
        
        self.notes_tree.column("note", anchor=tk.CENTER)
        self.notes_tree.column("coefficient", anchor=tk.CENTER)
        self.notes_tree.grid(row=0, column=0, sticky="nsew")
        self.notes_tree.bind("<<TreeviewSelect>>", self.on_note_selected)

        scrollbar = ttk.Scrollbar(notes_frame, orient="vertical", command=self.notes_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.notes_tree.configure(yscrollcommand=scrollbar.set)

    def _create_form_section(self, parent):
        """Crée la section du formulaire pour ajouter ou modifier une note."""
        form_frame = ttk.Frame(parent, padding="20")
        form_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)
        form_frame.columnconfigure(1, weight=1)

        # Élève
        ttk.Label(form_frame, text="Élève:", style='Form.TLabel').grid(row=0, column=0, sticky="w", pady=5)
        self.eleve_combo = ttk.Combobox(form_frame, state="readonly")
        self.eleve_combo.grid(row=0, column=1, sticky="ew", pady=5)

        # Note
        ttk.Label(form_frame, text="Note:", style='Form.TLabel').grid(row=1, column=0, sticky="w", pady=5)
        self.note_entry = ttk.Entry(form_frame)
        self.note_entry.grid(row=1, column=1, sticky="ew", pady=5)

        # Coefficient
        ttk.Label(form_frame, text="Coefficient:", style='Form.TLabel').grid(row=2, column=0, sticky="w", pady=5)
        self.coeff_entry = ttk.Entry(form_frame)
        self.coeff_entry.grid(row=2, column=1, sticky="ew", pady=5)
        self.coeff_entry.insert(0, "1")

        # Remarques
        ttk.Label(form_frame, text="Remarques:", style='Form.TLabel').grid(row=3, column=0, sticky="w", pady=5)
        self.remarques_entry = ttk.Entry(form_frame)
        self.remarques_entry.grid(row=3, column=1, sticky="ew", pady=5)

        self._create_form_buttons(form_frame)

    def _create_form_buttons(self, parent):
        """Crée les boutons d'action pour le formulaire."""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=4, column=1, sticky="e", pady=10)

        save_btn = ttk.Button(button_frame, text="Enregistrer", command=self.add_or_update_note)
        save_btn.pack(side="left", padx=5)

        delete_btn = ttk.Button(button_frame, text="Supprimer", command=self.delete_note)
        delete_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(button_frame, text="Effacer", command=self.clear_form)
        clear_btn.pack(side="left", padx=5)

    def load_data(self):
        """Charge les données initiales"""
        matieres = Matiere.get_all_with_details()
        self.matiere_combo['values'] = [f"{m['discipline']} - {m['nom_classe']} ({m['prenom_enseignant']} {m['nom_enseignant']})" for m in matieres]
        self.matieres_map = {f"{m['discipline']} - {m['nom_classe']} ({m['prenom_enseignant']} {m['nom_enseignant']})": m['numero_matiere'] for m in matieres}

    def on_matiere_selected(self, event):
        """Gère la sélection d'une matière"""
        selected_name = self.matiere_combo.get()
        matiere_id = self.matieres_map.get(selected_name)
        
        if matiere_id:
            matiere = Matiere.get_by_id(matiere_id)
            if matiere:
                classe = Classe.get_by_id(matiere.numero_classe)
                if classe:
                    self.info_classe_label.config(text=f"📚 Classe: {classe.nom_classe} | 📅 Année: {classe.annee_scolaire}")
                    self.load_notes(matiere_id)
                    self.load_eleves_for_combo(classe.numero_classe)
                else:
                    self.info_classe_label.config(text="📚 Classe: - | 📅 Année: -")
                    self.clear_notes_and_eleves()

    def load_notes(self, matiere_id):
        """Charge les notes pour la matière sélectionnée"""
        for item in self.notes_tree.get_children():
            self.notes_tree.delete(item)
        
        notes = Note.get_notes_by_matiere(matiere_id)
        
        self.notes_tree.tag_configure("even", background="#f8fafc")
        self.notes_tree.tag_configure("odd", background="#ffffff")
        
        for i, note in enumerate(notes):
            eleve = Eleve.get_by_id(note.numero_eleve)
            eleve_nom = f"{eleve.prenom_eleve} {eleve.nom_eleve}" if eleve else "N/A"
            tag = "even" if i % 2 == 0 else "odd"
            
            self.notes_tree.insert("", "end", iid=note.numero_note, values=(eleve_nom, note.note_valeur, note.coefficient, note.remarques_note or "-"), tags=(tag,))

    def load_eleves_for_combo(self, classe_id):
        """Charge les élèves dans la combobox en filtrant par l'année scolaire de la classe."""
        classe = Classe.get_by_id(classe_id)
        if not classe:
            self.eleve_combo['values'] = []
            self.eleve_combo.set('')
            return

        eleves = ClasseEleve.get_eleves_by_classe(classe_id, annee_scolaire=classe.annee_scolaire)
        
        self.eleve_combo['values'] = [f"{e.prenom_eleve} {e.nom_eleve}" for e in eleves]
        self.eleves_map = {f"{e.prenom_eleve} {e.nom_eleve}": e.numero_eleve for e in eleves}
        self.eleve_combo.set('') # Réinitialiser la sélection

    def on_note_selected(self, event):
        """Remplit le formulaire avec la note sélectionnée"""
        selected_item = self.notes_tree.focus()
        if not selected_item:
            return

        note = Note.get_by_id(selected_item)
        if note:
            eleve = Eleve.get_by_id(note.numero_eleve)
            if eleve:
                self.eleve_combo.set(f"{eleve.prenom_eleve} {eleve.nom_eleve}")
            
            self.note_entry.delete(0, tk.END)
            self.note_entry.insert(0, str(note.note_valeur))
            self.coeff_entry.delete(0, tk.END)
            self.coeff_entry.insert(0, str(note.coefficient))
            self.remarques_entry.delete(0, tk.END)
            self.remarques_entry.insert(0, note.remarques_note or "")

    def add_or_update_note(self):
        """Ajoute ou modifie une note"""
        selected_matiere_name = self.matiere_combo.get()
        if not selected_matiere_name:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une matière.")
            return

        selected_eleve_name = self.eleve_combo.get()
        if not selected_eleve_name:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un élève.")
            return

        try:
            note_valeur = float(self.note_entry.get())
            if not (0 <= note_valeur <= 20):
                messagebox.showerror("Erreur de saisie", "La note doit être comprise entre 0 et 20.")
                messagebox.showerror("Erreur de saisie", "La note doit être comprise entre 0 et 20.")
                return
            coefficient = int(self.coeff_entry.get())
            if coefficient <= 0:
                messagebox.showerror("Erreur de saisie", "Le coefficient doit être un nombre positif.")
                return
        except ValueError:
            messagebox.showerror("Erreur de saisie", "La note et le coefficient doivent être des nombres valides.")
            return

        remarques = self.remarques_entry.get()
        matiere_id = self.matieres_map[selected_matiere_name]
        eleve_id = self.eleves_map[selected_eleve_name]

        selected_note_id = self.notes_tree.focus()
        
        if selected_note_id:  # Mise à jour
            note_to_save = Note.get_by_id(selected_note_id)
            if note_to_save:
                note_to_save.numero_eleve = eleve_id
                note_to_save.numero_matiere = matiere_id
                note_to_save.note_valeur = note_valeur
                note_to_save.coefficient = coefficient
                note_to_save.remarques_note = remarques
        else:  # Ajout
            note_to_save = Note(numero_eleve=eleve_id, numero_matiere=matiere_id, note_valeur=note_valeur, coefficient=coefficient, remarques_note=remarques)

        if note_to_save and note_to_save.save():
            messagebox.showinfo("Succès", "Note enregistrée avec succès.")
            self.load_notes(matiere_id)
            self.clear_form()
        else:
            messagebox.showerror("Erreur", "Échec de l'enregistrement de la note.")

    def delete_note(self):
        """Supprime la note sélectionnée"""
        selected_item = self.notes_tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une note à supprimer.")
            return

        if messagebox.askyesno("Confirmation", "Êtes-vous sûr de vouloir supprimer cette note ?"):
            note = Note.get_by_id(selected_item)
            if note and note.delete():
                messagebox.showinfo("Succès", "Note supprimée avec succès.")
                self.load_notes(note.numero_matiere)
                self.clear_form()
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de la note.")

    def clear_form(self):
        """Réinitialise le formulaire"""
        self.eleve_combo.set('')
        self.note_entry.delete(0, tk.END)
        self.coeff_entry.delete(0, tk.END)
        self.coeff_entry.insert(0, "1")
        self.remarques_entry.delete(0, tk.END)
        if self.notes_tree.focus():
            self.notes_tree.selection_remove(self.notes_tree.focus())

    def clear_notes_and_eleves(self):
        """Efface les notes et élèves affichés"""
        for item in self.notes_tree.get_children():
            self.notes_tree.delete(item)
        self.eleve_combo['values'] = []
        self.eleve_combo.set('')
