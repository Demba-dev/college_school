import tkinter as tk
from tkinter import ttk, messagebox
from .base_frame import BaseFrame
from models.classe import Classe
from models.matiere import Matiere
from models.enseignant import Enseignant
from models.classe_eleve import ClasseEleve
from models.eleve import Eleve

class UpdateClasseFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        self.selected_classe_id = tk.StringVar()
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
        title_label = ttk.Label(self, text="Mise à Jour Classe", style='Header.TLabel')
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        # Frame principal
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        main_frame.columnconfigure(1, weight=1)

        # Sélection de la classe
        ttk.Label(main_frame, text="Choisir une classe:").grid(row=0, column=0, sticky="w", pady=5)
        self.classe_combo = ttk.Combobox(main_frame, textvariable=self.selected_classe_id, state="readonly")
        self.classe_combo.grid(row=0, column=1, sticky="ew", pady=5)
        self.classe_combo.bind("<<ComboboxSelected>>", self.on_classe_selected)

        # Champs du formulaire
        form_fields = [
            ("Nom de la classe:", "nom_classe"),
            ("Année scolaire:", "annee_scolaire"),
            ("Remarques:", "remarques_classe")
        ]

        self.entries = {}
        for i, (label_text, field) in enumerate(form_fields, start=1):
            ttk.Label(main_frame, text=label_text).grid(row=i, column=0, sticky="w", pady=5)
            self.entries[field] = ttk.Entry(main_frame)
            self.entries[field].grid(row=i, column=1, sticky="ew", pady=5)

        # Bouton de mise à jour
        update_button = ttk.Button(main_frame, text="Mettre à jour", command=self.update_classe, style='Action.TButton')
        update_button.grid(row=len(form_fields) + 1, column=1, sticky="e", pady=20)

        # Sous-formulaires
        notebook = ttk.Notebook(self)
        notebook.grid(row=2, column=0, sticky="nsew", padx=20, pady=10)

        # Sous-formulaire pour les matières
        matieres_frame = ttk.Frame(notebook, padding="10")
        notebook.add(matieres_frame, text="Matières")
        matieres_frame.columnconfigure(0, weight=1)
        matieres_frame.rowconfigure(0, weight=1)
        self.matieres_tree = ttk.Treeview(matieres_frame, columns=("enseignant", "discipline"), show="headings", style="Custom.Treeview")
        self.matieres_tree.heading("enseignant", text="Enseignant")
        self.matieres_tree.heading("discipline", text="Discipline")
        self.matieres_tree.grid(row=0, column=0, sticky="nsew")

        # Sous-formulaire pour les élèves
        eleves_frame = ttk.Frame(notebook, padding="10")
        notebook.add(eleves_frame, text="Élèves")
        eleves_frame.columnconfigure(0, weight=1)
        eleves_frame.rowconfigure(0, weight=1)
        self.eleves_tree = ttk.Treeview(eleves_frame, columns=("numero_eleve", "nom_eleve", "date_naissance"), show="headings", style="Custom.Treeview")
        self.eleves_tree.heading("numero_eleve", text="Numéro Élève")
        self.eleves_tree.heading("nom_eleve", text="Nom de l'Élève")
        self.eleves_tree.heading("date_naissance", text="Date de Naissance")
        self.eleves_tree.grid(row=0, column=0, sticky="nsew")

    def load_data(self):
        classes = Classe.get_all()
        self.classe_combo['values'] = [c.nom_classe for c in classes]
        self.classes_map = {c.nom_classe: c.numero_classe for c in classes}

    def on_classe_selected(self, event):
        selected_name = self.classe_combo.get()
        classe_id = self.classes_map.get(selected_name)
        if classe_id:
            classe = Classe.get_by_id(classe_id)
            if classe:
                self.fill_form(classe)
                self.load_matieres(classe_id)
                self.load_eleves(classe_id)

    def fill_form(self, classe):
        self.entries["nom_classe"].delete(0, tk.END)
        self.entries["nom_classe"].insert(0, classe.nom_classe)
        self.entries["annee_scolaire"].delete(0, tk.END)
        self.entries["annee_scolaire"].insert(0, classe.annee_scolaire)
        self.entries["remarques_classe"].delete(0, tk.END)
        self.entries["remarques_classe"].insert(0, classe.remarques_classe)

    def load_matieres(self, classe_id):
        for item in self.matieres_tree.get_children():
            self.matieres_tree.delete(item)
        
        matieres = Matiere.get_all() # Simplifié, idéalement filtrer par classe
        for matiere in matieres:
            if matiere.numero_classe == classe_id:
                enseignant = Enseignant.get_by_id(matiere.numero_enseignant)
                enseignant_nom = f"{enseignant.prenom_enseignant} {enseignant.nom_enseignant}" if enseignant else "N/A"
                self.matieres_tree.insert("", "end", values=(enseignant_nom, matiere.discipline))

    def load_eleves(self, classe_id):
        for item in self.eleves_tree.get_children():
            self.eleves_tree.delete(item)
        
        eleves = ClasseEleve.get_eleves_by_classe(classe_id)
        for eleve in eleves:
            self.eleves_tree.insert("", "end", values=(eleve.numero_eleve, f"{eleve.prenom_eleve} {eleve.nom_eleve}", eleve.date_de_naissance))

    def update_classe(self):
        selected_name = self.classe_combo.get()
        if not selected_name:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une classe.")
            return

        classe_id = self.classes_map.get(selected_name)
        classe = Classe.get_by_id(classe_id)

        if classe:
            classe.nom_classe = self.entries["nom_classe"].get()
            classe.annee_scolaire = self.entries["annee_scolaire"].get()
            classe.remarques_classe = self.entries["remarques_classe"].get()

            if classe.save():
                messagebox.showinfo("Succès", "Classe mise à jour avec succès.")
                self.load_data()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de la classe.")
