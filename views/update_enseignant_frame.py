import tkinter as tk
from tkinter import ttk, messagebox
from .base_frame import BaseFrame
from models.enseignant import Enseignant
from models.ville import Ville

class UpdateEnseignantFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        self.selected_enseignant_id = tk.StringVar()
        self.villes = []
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

        self.create_widgets()

    def create_widgets(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # Titre
        title_label = ttk.Label(self, text="Mise à Jour Enseignant", style='Header.TLabel')
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        # Frame principal
        main_frame = ttk.Frame(self, padding="20")
        main_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        main_frame.columnconfigure(1, weight=1)

        # Sélection de l'enseignant
        ttk.Label(main_frame, text="Choisir un enseignant:").grid(row=0, column=0, sticky="w", pady=5)
        self.enseignant_combo = ttk.Combobox(main_frame, textvariable=self.selected_enseignant_id, state="readonly")
        self.enseignant_combo.grid(row=0, column=1, sticky="ew", pady=5)
        self.enseignant_combo.bind("<<ComboboxSelected>>", self.on_enseignant_selected)

        # Champs du formulaire
        form_fields = [
            ("Prénom:", "prenom_enseignant"),
            ("Nom:", "nom_enseignant"),
            ("Adresse:", "adresse"),
            ("Téléphone:", "telephone"),
            ("Email:", "email"),
            ("Ville:", "ville"),
            ("Code Postal:", "code_postal")
        ]

        self.entries = {}
        for i, (label_text, field) in enumerate(form_fields, start=1):
            ttk.Label(main_frame, text=label_text).grid(row=i, column=0, sticky="w", pady=5)
            if field == "ville":
                self.entries[field] = ttk.Combobox(main_frame, state="readonly")
            else:
                self.entries[field] = ttk.Entry(main_frame)
            self.entries[field].grid(row=i, column=1, sticky="ew", pady=5)

        # Bouton de mise à jour
        update_button = ttk.Button(main_frame, text="Mettre à jour", command=self.update_enseignant, style='Action.TButton')
        update_button.grid(row=len(form_fields) + 1, column=1, sticky="e", pady=20)

    def load_data(self):
        enseignants = Enseignant.get_all()
        self.enseignant_combo['values'] = [f"{e.prenom_enseignant} {e.nom_enseignant}" for e in enseignants]
        self.enseignants_map = {f"{e.prenom_enseignant} {e.nom_enseignant}": e.numero_enseignant for e in enseignants}

        self.villes = Ville.get_all()
        self.entries['ville']['values'] = [v.nom_ville for v in self.villes]
        self.villes_map = {v.nom_ville: v.code_ville for v in self.villes}
        self.villes_id_map = {v.code_ville: v for v in self.villes}

    def on_enseignant_selected(self, event):
        selected_name = self.enseignant_combo.get()
        enseignant_id = self.enseignants_map.get(selected_name)
        if enseignant_id:
            enseignant = Enseignant.get_by_id(enseignant_id)
            if enseignant:
                self.fill_form(enseignant)

    def fill_form(self, enseignant):
        self.entries["prenom_enseignant"].delete(0, tk.END)
        self.entries["prenom_enseignant"].insert(0, enseignant.prenom_enseignant)
        self.entries["nom_enseignant"].delete(0, tk.END)
        self.entries["nom_enseignant"].insert(0, enseignant.nom_enseignant)
        self.entries["adresse"].delete(0, tk.END)
        self.entries["adresse"].insert(0, enseignant.adresse)
        self.entries["telephone"].delete(0, tk.END)
        self.entries["telephone"].insert(0, enseignant.telephone)
        self.entries["email"].delete(0, tk.END)
        self.entries["email"].insert(0, enseignant.email)

        if enseignant.code_ville and enseignant.code_ville in self.villes_id_map:
            ville = self.villes_id_map[enseignant.code_ville]
            self.entries["ville"].set(ville.nom_ville)
            self.entries["code_postal"].config(state='normal')
            self.entries["code_postal"].delete(0, tk.END)
            self.entries["code_postal"].insert(0, ville.code_postal)
            self.entries["code_postal"].config(state='readonly')
        else:
            self.entries["ville"].set("")
            self.entries["code_postal"].config(state='normal')
            self.entries["code_postal"].delete(0, tk.END)
            self.entries["code_postal"].config(state='readonly')

    def update_enseignant(self):
        selected_name = self.enseignant_combo.get()
        if not selected_name:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un enseignant.")
            return

        enseignant_id = self.enseignants_map.get(selected_name)
        enseignant = Enseignant.get_by_id(enseignant_id)

        if enseignant:
            enseignant.prenom_enseignant = self.entries["prenom_enseignant"].get()
            enseignant.nom_enseignant = self.entries["nom_enseignant"].get()
            enseignant.adresse = self.entries["adresse"].get()
            enseignant.telephone = self.entries["telephone"].get()
            enseignant.email = self.entries["email"].get()
            
            selected_ville_nom = self.entries["ville"].get()
            enseignant.code_ville = self.villes_map.get(selected_ville_nom)

            if enseignant.save():
                messagebox.showinfo("Succès", "Enseignant mis à jour avec succès.")
                self.load_data()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de l'enseignant.")
