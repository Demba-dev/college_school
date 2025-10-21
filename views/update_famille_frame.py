import tkinter as tk
from tkinter import ttk, messagebox
from .base_frame import BaseFrame
from models.famille import Famille
from models.ville import Ville
from models.eleve import Eleve

class UpdateFamilleFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        self.selected_famille_id = tk.StringVar()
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
        
        self.style.configure("Custom.Treeview", background=self.card_color, fieldbackground=self.card_color, foreground=self.text_color, rowheight=25, borderwidth=0)
        self.style.configure("Custom.Treeview.Heading", font=('Helvetica', 11, 'bold'), background=self.primary_color, foreground='white', relief="flat")

        self.create_widgets()

    def create_widgets(self):
        # Conteneur principal qui utilisera pack
        container = ttk.Frame(self)
        container.pack(fill=tk.BOTH, expand=True)

        # Titre
        title_label = ttk.Label(container, text="Mise à Jour Famille", style='Header.TLabel')
        title_label.pack(side=tk.TOP, anchor="w", padx=20, pady=(20, 10))

        # Frame pour le formulaire principal
        main_frame = ttk.Frame(container, padding="20")
        main_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=10)
        main_frame.columnconfigure(1, weight=1)

        # Sélection de la famille
        ttk.Label(main_frame, text="Choisir une famille:").grid(row=0, column=0, sticky="w", pady=5)
        self.famille_combo = ttk.Combobox(main_frame, textvariable=self.selected_famille_id, state="readonly")
        self.famille_combo.grid(row=0, column=1, sticky="ew", pady=5)
        self.famille_combo.bind("<<ComboboxSelected>>", self.on_famille_selected)

        # Champs du formulaire
        form_fields = [
            ("Prénom Responsable:", "prenom_responsable"),
            ("Nom Responsable:", "nom_responsable"),
            ("Adresse:", "adresse"),
            ("Téléphone:", "telephone"),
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
        update_button = ttk.Button(main_frame, text="Mettre à jour", command=self.update_famille, style='Action.TButton')
        update_button.grid(row=len(form_fields) + 1, column=1, sticky="e", pady=20)

        # Frame pour la liste des élèves
        eleves_frame = ttk.LabelFrame(container, text="Élèves de la famille", padding="10")
        eleves_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        eleves_frame.columnconfigure(0, weight=1)
        eleves_frame.rowconfigure(0, weight=1)

        self.eleves_tree = ttk.Treeview(eleves_frame, columns=("nom", "prenom", "date_naissance"), show="headings", style="Custom.Treeview")
        self.eleves_tree.heading("nom", text="Nom")
        self.eleves_tree.heading("prenom", text="Prénom")
        self.eleves_tree.heading("date_naissance", text="Date de Naissance")
        self.eleves_tree.grid(row=0, column=0, sticky="nsew")

    def load_data(self):
        familles = Famille.get_all()
        self.famille_combo['values'] = [f"{f.prenom_responsable} {f.nom_responsable}" for f in familles]
        self.familles_map = {f"{f.prenom_responsable} {f.nom_responsable}": f.numero_famille for f in familles}

        self.villes = Ville.get_all()
        self.entries['ville']['values'] = [v.nom_ville for v in self.villes]
        self.villes_map = {v.nom_ville: v.code_ville for v in self.villes}
        self.villes_id_map = {v.code_ville: v for v in self.villes}

    def on_famille_selected(self, event):
        selected_name = self.famille_combo.get()
        famille_id = self.familles_map.get(selected_name)
        if famille_id:
            famille = Famille.get_by_id(famille_id)
            if famille:
                self.fill_form(famille)
                self.load_eleves(famille_id)

    def fill_form(self, famille):
        self.entries["prenom_responsable"].delete(0, tk.END)
        self.entries["prenom_responsable"].insert(0, famille.prenom_responsable)
        self.entries["nom_responsable"].delete(0, tk.END)
        self.entries["nom_responsable"].insert(0, famille.nom_responsable)
        self.entries["adresse"].delete(0, tk.END)
        self.entries["adresse"].insert(0, famille.adresse)
        self.entries["telephone"].delete(0, tk.END)
        self.entries["telephone"].insert(0, famille.telephone)

        if famille.code_ville and famille.code_ville in self.villes_id_map:
            ville = self.villes_id_map[famille.code_ville]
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

    def load_eleves(self, famille_id):
        for item in self.eleves_tree.get_children():
            self.eleves_tree.delete(item)
        
        eleves = Eleve.get_by_famille(famille_id)
        for eleve in eleves:
            self.eleves_tree.insert("", "end", values=(eleve.nom_eleve, eleve.prenom_eleve, eleve.date_de_naissance))

    def update_famille(self):
        selected_name = self.famille_combo.get()
        if not selected_name:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une famille.")
            return

        famille_id = self.familles_map.get(selected_name)
        famille = Famille.get_by_id(famille_id)

        if famille:
            famille.prenom_responsable = self.entries["prenom_responsable"].get()
            famille.nom_responsable = self.entries["nom_responsable"].get()
            famille.adresse = self.entries["adresse"].get()
            famille.telephone = self.entries["telephone"].get()
            
            selected_ville_nom = self.entries["ville"].get()
            famille.code_ville = self.villes_map.get(selected_ville_nom)

            if famille.save():
                messagebox.showinfo("Succès", "Famille mise à jour avec succès.")
                self.load_data()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de la famille.")
