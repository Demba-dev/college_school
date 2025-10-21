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
        super().__init__(parent, app)
        # setup_ui() est déjà appelé par super().__init__()
        self.load_data()

    def setup_ui(self):
        self.style = ttk.Style()
        self.style.theme_use("default")

        # Couleurs
        self.background_color = "#F0F0F0"
        self.card_color = "#FFFFFF"
        self.text_color = "#333333"
        self.primary_color = "#6c757d"
        self.hover_color = "#5a6268"

        self.style.configure('TFrame', background=self.background_color)
        self.configure(style='TFrame')
        
        self.style.configure('Header.TLabel', font=('Helvetica', 18, 'bold'), background=self.background_color, foreground=self.text_color)
        self.style.configure('Action.TButton', font=('Helvetica', 10, 'bold'), background=self.primary_color, foreground='white', borderwidth=0)
        self.style.map('Action.TButton', background=[('active', self.hover_color)])
        
        self.style.configure("Custom.Treeview", background=self.card_color, fieldbackground=self.card_color, foreground=self.text_color, rowheight=25, borderwidth=0)
        self.style.configure("Custom.Treeview.Heading", font=('Helvetica', 11, 'bold'), background=self.primary_color, foreground='white', relief="flat")

        self.create_widgets()

    def create_widgets(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Titre
        title_label = ttk.Label(self, text="Attribution des Notes", style='Header.TLabel')
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        # Frame principal
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        main_frame.columnconfigure(1, weight=1)

        # Sélection de la matière
        ttk.Label(main_frame, text="Choisir une matière:").grid(row=0, column=0, sticky="w", pady=5)
        self.matiere_combo = ttk.Combobox(main_frame, textvariable=self.selected_matiere_id, state="readonly", width=50)
        self.matiere_combo.grid(row=0, column=1, sticky="ew", pady=5)
        self.matiere_combo.bind("<<ComboboxSelected>>", self.on_matiere_selected)

        # Informations complémentaires
        self.info_classe_label = ttk.Label(main_frame, text="Classe: - | Année: -")
        self.info_classe_label.grid(row=1, column=1, sticky="w", pady=5)

        # Sous-formulaire pour les notes
        notes_frame = ttk.LabelFrame(self, text="Notes", padding="10")
        notes_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)
        notes_frame.columnconfigure(0, weight=1)
        notes_frame.rowconfigure(0, weight=1)

        self.notes_tree = ttk.Treeview(notes_frame, columns=("eleve", "note", "coefficient", "remarques"), show="headings", style="Custom.Treeview")
        self.notes_tree.heading("eleve", text="Élève")
        self.notes_tree.heading("note", text="Note")
        self.notes_tree.heading("coefficient", text="Coefficient")
        self.notes_tree.heading("remarques", text="Remarques")
        self.notes_tree.grid(row=0, column=0, sticky="nsew")
        self.notes_tree.bind("<<TreeviewSelect>>", self.on_note_selected)

        # Formulaire d'ajout/modification de note
        add_note_frame = ttk.Frame(notes_frame, padding="10")
        add_note_frame.grid(row=1, column=0, sticky="ew", pady=10)

        ttk.Label(add_note_frame, text="Élève:").grid(row=0, column=0, padx=5, pady=5)
        self.eleve_combo = ttk.Combobox(add_note_frame, state="readonly")
        self.eleve_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(add_note_frame, text="Note:").grid(row=0, column=2, padx=5, pady=5)
        self.note_entry = ttk.Entry(add_note_frame, width=10)
        self.note_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(add_note_frame, text="Coeff:").grid(row=0, column=4, padx=5, pady=5)
        self.coeff_entry = ttk.Entry(add_note_frame, width=5)
        self.coeff_entry.grid(row=0, column=5, padx=5, pady=5)
        self.coeff_entry.insert(0, "1")

        ttk.Label(add_note_frame, text="Remarques:").grid(row=1, column=0, padx=5, pady=5)
        self.remarques_entry = ttk.Entry(add_note_frame)
        self.remarques_entry.grid(row=1, column=1, columnspan=5, sticky="ew", padx=5, pady=5)

        ttk.Button(add_note_frame, text="Ajouter/Modifier Note", command=self.add_or_update_note, style='Action.TButton').grid(row=2, column=1, columnspan=2, pady=10)
        ttk.Button(add_note_frame, text="Supprimer Note", command=self.delete_note, style='Action.TButton').grid(row=2, column=3, columnspan=2, pady=10)

    def load_data(self):
        matieres = Matiere.get_all_with_details()
        self.matiere_combo['values'] = [f"{m['discipline']} - {m['nom_classe']} ({m['prenom_enseignant']} {m['nom_enseignant']})" for m in matieres]
        self.matieres_map = {f"{m['discipline']} - {m['nom_classe']} ({m['prenom_enseignant']} {m['nom_enseignant']})": m['numero_matiere'] for m in matieres}

    def on_matiere_selected(self, event):
        selected_name = self.matiere_combo.get()
        matiere_id = self.matieres_map.get(selected_name)
        if matiere_id:
            matiere = Matiere.get_by_id(matiere_id)
            if matiere:
                classe = Classe.get_by_id(matiere.numero_classe)
                if classe:
                    self.info_classe_label.config(text=f"Classe: {classe.nom_classe} | Année: {classe.annee_scolaire}")
                    self.load_notes(matiere_id)
                    self.load_eleves_for_combo(classe.numero_classe)
                else:
                    self.info_classe_label.config(text="Classe: - | Année: -")
                    self.clear_notes_and_eleves()

    def load_notes(self, matiere_id):
        for item in self.notes_tree.get_children():
            self.notes_tree.delete(item)
        
        notes = Note.get_notes_by_matiere(matiere_id)
        for note in notes:
            eleve = Eleve.get_by_id(note.numero_eleve)
            eleve_nom = f"{eleve.prenom_eleve} {eleve.nom_eleve}" if eleve else "N/A"
            self.notes_tree.insert("", "end", iid=note.numero_note, values=(eleve_nom, note.note_valeur, note.coefficient, note.remarques_note))

    def load_eleves_for_combo(self, classe_id):
        eleves = ClasseEleve.get_eleves_by_classe(classe_id)
        self.eleve_combo['values'] = [f"{e.prenom_eleve} {e.nom_eleve}" for e in eleves]
        self.eleves_map = {f"{e.prenom_eleve} {e.nom_eleve}": e.numero_eleve for e in eleves}

    def on_note_selected(self, event):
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
            coefficient = int(self.coeff_entry.get())
        except ValueError:
            messagebox.showerror("Erreur de saisie", "La note et le coefficient doivent être des nombres.")
            return

        remarques = self.remarques_entry.get()
        matiere_id = self.matieres_map[selected_matiere_name]
        eleve_id = self.eleves_map[selected_eleve_name]

        selected_note_id = self.notes_tree.focus()
        note_to_save = None
        if selected_note_id: # Mise à jour
            note_to_save = Note.get_by_id(selected_note_id)
            if note_to_save:
                note_to_save.numero_eleve = eleve_id
                note_to_save.numero_matiere = matiere_id
                note_to_save.note_valeur = note_valeur
                note_to_save.coefficient = coefficient
                note_to_save.remarques_note = remarques
        else: # Ajout
            note_to_save = Note(numero_eleve=eleve_id, numero_matiere=matiere_id, note_valeur=note_valeur, coefficient=coefficient, remarques_note=remarques)

        if note_to_save and note_to_save.save():
            messagebox.showinfo("Succès", "Note enregistrée avec succès.")
            self.load_notes(matiere_id)
            self.clear_form()
        else:
            messagebox.showerror("Erreur", "Échec de l'enregistrement de la note.")

    def delete_note(self):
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
        self.eleve_combo.set('')
        self.note_entry.delete(0, tk.END)
        self.coeff_entry.delete(0, tk.END)
        self.coeff_entry.insert(0, "1")
        self.remarques_entry.delete(0, tk.END)
        self.notes_tree.selection_remove(self.notes_tree.focus())

    def clear_notes_and_eleves(self):
        for item in self.notes_tree.get_children():
            self.notes_tree.delete(item)
        self.eleve_combo['values'] = []
        self.eleve_combo.set('')
