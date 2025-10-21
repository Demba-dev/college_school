import tkinter as tk
from tkinter import ttk, messagebox

# Importez la BaseFrame et les modèles/dialogues nécessaires
from .base_frame import BaseFrame
from models.famille import Famille
from models.ville import Ville
from dialogs.add_edit_famille_dialog import AddEditFamilleDialog


class FamilleFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)


    def setup_ui(self):
        """Configure l'interface utilisateur et les styles."""
        self.style = ttk.Style()
        self.style.theme_use("default")

        # Couleurs
        self.background_color = "#F0F0F0"
        self.card_color = "#FFFFFF"
        self.text_color = "#333333"
        self.primary_color = "#6c757d"
        self.hover_color = "#5a6268"
        self.border_color = "#E0E0E0"

        # Style pour le frame principal
        self.style.configure('Famille.TFrame', background=self.background_color)
        self.configure(style='Famille.TFrame')
        
        # Style pour les autres frames
        self.style.configure('TFrame', background=self.background_color)

        # Style pour le titre
        self.style.configure('Header.TLabel', font=('Helvetica', 18, 'bold'), background=self.background_color, foreground=self.text_color)

        # Style pour les boutons
        self.style.configure('Action.TButton', font=('Helvetica', 10, 'bold'), background=self.primary_color, foreground='white', borderwidth=0)
        self.style.map('Action.TButton', background=[('active', self.hover_color)])

        # Style pour le Treeview
        self.style.configure("Custom.Treeview", background=self.card_color, fieldbackground=self.card_color, foreground=self.text_color, rowheight=25, borderwidth=0)
        self.style.configure("Custom.Treeview.Heading", font=('Helvetica', 11, 'bold'), background=self.primary_color, foreground='white', relief="flat")
        self.style.map("Custom.Treeview.Heading", background=[('active', self.hover_color)])

        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        """Crée les widgets avec un design amélioré."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Titre
        title_label = ttk.Label(self, text="Gestion des Familles", style='Header.TLabel')
        title_label.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        # Frame pour les actions et la recherche
        controls_frame = ttk.Frame(self)
        controls_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        controls_frame.columnconfigure(1, weight=1)

        # Frame pour les boutons
        buttons_frame = ttk.Frame(controls_frame)
        buttons_frame.grid(row=0, column=0, sticky="w")

        ttk.Button(buttons_frame, text="Ajouter", command=self._add_famille, style='Action.TButton').pack(side="left", padx=(0, 5))
        ttk.Button(buttons_frame, text="Modifier", command=self._edit_famille, style='Action.TButton').pack(side="left", padx=5)
        ttk.Button(buttons_frame, text="Supprimer", command=self._delete_famille, style='Action.TButton').pack(side="left", padx=5)
        ttk.Button(buttons_frame, text="Actualiser", command=self.load_data, style='Action.TButton').pack(side="left", padx=5)
        
        # Barre de recherche
        search_frame = ttk.Frame(controls_frame)
        search_frame.grid(row=0, column=2, sticky="e")
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.filter_data)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30, font=('Helvetica', 10))
        search_entry.pack(side="left", padx=5)
        search_entry.insert(0, "Rechercher par nom ou prénom...")
        search_entry.bind("<FocusIn>", lambda e: e.widget.delete(0, tk.END) if e.widget.get() == "Rechercher par nom ou prénom..." else None)
        search_entry.bind("<FocusOut>", lambda e: e.widget.insert(0, "Rechercher par nom ou prénom...") if not e.widget.get() else None)

        # Treeview
        tree_container = ttk.Frame(self, style="TFrame")
        tree_container.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        tree_container.columnconfigure(0, weight=1)
        tree_container.rowconfigure(0, weight=1)

        columns = ("id", "prenom_resp", "nom_resp", "adresse", "ville", "telephone")
        self.tree = ttk.Treeview(tree_container, columns=columns, show="headings", selectmode="browse", style="Custom.Treeview")

        self.tree.heading("id", text="ID", anchor=tk.W)
        self.tree.heading("prenom_resp", text="Prénom Resp.", anchor=tk.W)
        self.tree.heading("nom_resp", text="Nom Resp.", anchor=tk.W)
        self.tree.heading("adresse", text="Adresse", anchor=tk.W)
        self.tree.heading("ville", text="Ville", anchor=tk.W)
        self.tree.heading("telephone", text="Téléphone", anchor=tk.W)

        self.tree.column("id", width=50, stretch=tk.NO, anchor=tk.W)
        self.tree.column("prenom_resp", width=150, anchor=tk.W)
        self.tree.column("nom_resp", width=150, anchor=tk.W)
        self.tree.column("adresse", width=200, anchor=tk.W)
        self.tree.column("ville", width=100, anchor=tk.W)
        self.tree.column("telephone", width=120, anchor=tk.W)

        self.tree.grid(row=0, column=0, sticky="nsew")

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def load_data(self):
        """Charge les données des familles dans le Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        familles = Famille.get_all()
        for famille in familles:
            ville_name = ""
            if famille.code_ville:
                ville = Ville.get_by_id(famille.code_ville)
                if ville:
                    ville_name = ville.nom_ville
            self.tree.insert("", "end", iid=famille.numero_famille, values=(
                famille.numero_famille,
                famille.prenom_responsable,
                famille.nom_responsable,
                famille.adresse,
                ville_name,
                famille.telephone
            ))
        print("Données des familles chargées.")

    def _add_famille(self):
        """Ouvre le dialogue pour ajouter une nouvelle famille."""
        dialog = AddEditFamilleDialog(self.app)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Famille ajoutée avec succès.")

    def _edit_famille(self):
        """Ouvre le dialogue pour modifier la famille sélectionnée."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une famille à modifier.")
            return

        # Correction ici - utiliser selected_item directement comme ID
        famille_id = selected_item

        dialog = AddEditFamilleDialog(self.app, famille_id=famille_id)
        if dialog.show():
            self.load_data()
            messagebox.showinfo("Succès", "Famille modifiée avec succès.")

    def _delete_famille(self):
        """Supprime la famille sélectionnée."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner une famille à supprimer.")
            return

        # Correction ici aussi
        famille_id = selected_item
        if messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer la famille ID {famille_id} ?"):
            famille_to_delete = Famille.get_by_id(famille_id)
            if famille_to_delete and famille_to_delete.delete():
                self.load_data()
                messagebox.showinfo("Succès", "Famille supprimée avec succès.")
            else:
                messagebox.showerror("Erreur", "Échec de la suppression de la famille.")

    def filter_data(self, *args):
        """
        Filtre les données affichées en fonction du texte de recherche.
        """
        search_text = self.search_var.get().lower()
        if search_text == "rechercher par nom ou prénom...":
            return
            
        # Effacer les données existantes
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Si le champ de recherche est vide, recharger toutes les données
        if not search_text:
            self.load_data()
            return
            
        # Récupérer toutes les familles
        familles = Famille.get_all()
        
        # Filtrer les familles en fonction du texte de recherche
        for famille in familles:
            nom_complet = f"{famille.prenom_responsable} {famille.nom_responsable}".lower()
            ville_name = ""
            
            if famille.code_ville:
                ville = Ville.get_by_id(famille.code_ville)
                if ville:
                    ville_name = ville.nom_ville.lower()
                    
            # Vérifier si le texte de recherche est dans le nom, prénom, adresse ou ville
            if (search_text in nom_complet or 
                search_text in famille.adresse.lower() or 
                search_text in ville_name or
                search_text in famille.telephone.lower()):
                
                self.tree.insert("", "end", iid=famille.numero_famille, values=(
                    famille.numero_famille,
                    famille.prenom_responsable,
                    famille.nom_responsable,
                    famille.adresse,
                    ville_name.title() if ville_name else "",
                    famille.telephone
                ))


