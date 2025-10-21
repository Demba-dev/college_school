# views/accueil_frame.py
import tkinter as tk
from tkinter import ttk
from .base_frame import BaseFrame

# Import des frames pour la navigation
from views.famille_frame import FamilleFrame
from views.enseignant_frame import EnseignantFrame
from views.eleve_frame import EleveFrame
from views.classe_frame import ClasseFrame
from views.matiere_frame import MatiereFrame
from views.note_frame import NoteFrame
from views.ville_frame import VilleFrame
from views.bulletin_frame import BulletinFrame

class AccueilFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)
        
    def setup_ui(self):
        """Configure l'interface utilisateur de la page d'accueil."""
        style = ttk.Style()

        # Palette de couleurs améliorée
        self.background_color = "#F0F0F0"  # Gris très clair pour le fond
        self.card_color = "#FFFFFF"       # Blanc pour les cartes
        self.text_color = "#333333"       # Gris foncé pour le texte
        self.primary_color = "#6c757d"    # Gris moyen pour les accents
        self.hover_color = "#5a6268"      # Gris plus foncé pour le survol

        # Configuration des styles
        style.configure('Accueil.TFrame', background=self.background_color)
        
        style.configure('AccueilTitle.TLabel', 
                        font=('Helvetica', 24, 'bold'), 
                        foreground=self.text_color, 
                        background=self.background_color)
                        
        style.configure('AccueilDesc.TLabel', 
                        font=('Helvetica', 14), 
                        foreground=self.primary_color, 
                        background=self.background_color)

        # Style pour les cartes des modules
        style.configure('ModuleCard.TFrame', 
                        background=self.card_color, 
                        relief='solid', 
                        borderwidth=1,
                        bordercolor="#E0E0E0")

        # Style pour les boutons de module
        style.configure('Module.TButton', 
                        font=('Helvetica', 12, 'bold'),
                        background=self.primary_color,
                        foreground='white',
                        borderwidth=0,
                        focuscolor=self.primary_color,
                        focusthickness=0)
        style.map('Module.TButton',
                  background=[('active', self.hover_color)],
                  relief=[('pressed', 'sunken')])

        # Style pour les descriptions de modules
        style.configure('ModuleDesc.TLabel', 
                        font=('Helvetica', 10),
                        foreground=self.text_color,
                        background=self.card_color)
        
        self.configure(style='Accueil.TFrame')
        self.create_widgets()

    def load_data(self):
        """Implémentation de la méthode abstraite de BaseFrame."""
        # Pas de données à charger pour la page d'accueil
        pass
        
    def create_widgets(self):
        """Crée les widgets pour la page d'accueil avec des boutons pour chaque module."""
        # Titre de la page d'accueil
        title_label = ttk.Label(
            self, 
            text="Bienvenue dans l'Application de Gestion Scolaire",
            style='AccueilTitle.TLabel'
        )
        title_label.pack(pady=(50, 10))
        
        # Description
        description = ttk.Label(
            self,
            text="Sélectionnez un module pour commencer",
            style='AccueilDesc.TLabel'
        )
        description.pack(pady=(0, 50))
        
        # Conteneur principal pour centrer la grille
        main_container = ttk.Frame(self, style='Accueil.TFrame')
        main_container.pack(fill="both", expand=True)

        # Conteneur pour les boutons, centré
        buttons_frame = ttk.Frame(main_container, style='Accueil.TFrame')
        buttons_frame.pack()
        
        # Configuration de la grille pour les boutons
        for i in range(4):
            buttons_frame.columnconfigure(i, weight=1)
        for i in range(2):
            buttons_frame.rowconfigure(i, weight=1)
        
        # Données pour les boutons
        buttons_data = [
            ("Familles", FamilleFrame, "Gérer les informations des familles"),
            ("Élèves", EleveFrame, "Gérer les dossiers des élèves"),
            ("Enseignants", EnseignantFrame, "Gérer les enseignants"),
            ("Classes", ClasseFrame, "Gérer les classes"),
            ("Matières", MatiereFrame, "Gérer les matières enseignées"),
            ("Notes", NoteFrame, "Gérer les notes des élèves"),
            ("Villes", VilleFrame, "Gérer les villes"),
            ("Bulletins", BulletinFrame, "Générer les bulletins de notes"),
        ]
        
        # Création des boutons dans une grille 2x4
        for i, (text, frame_class, description) in enumerate(buttons_data):
            row = i // 4
            col = i % 4
            
            # Conteneur pour chaque carte de module
            button_container = ttk.Frame(buttons_frame, style='ModuleCard.TFrame', padding=20)
            button_container.grid(row=row, column=col, padx=20, pady=20, sticky="nsew")
            button_container.columnconfigure(0, weight=1)

            # Titre du module (remplace le texte du bouton)
            title_module = ttk.Label(button_container, text=text, font=('Helvetica', 14, 'bold'), background=self.card_color, foreground=self.text_color)
            title_module.grid(row=0, column=0, pady=(0, 10), sticky="ew")

            # Description du module
            desc_label = ttk.Label(
                button_container,
                text=description,
                style='ModuleDesc.TLabel',
                wraplength=180,
                justify="center"
            )
            desc_label.grid(row=1, column=0, pady=(0, 20), sticky="ew")

            # Bouton "Accéder"
            btn = ttk.Button(
                button_container, 
                text="Accéder",
                command=lambda fc=frame_class: self.app.show_frame(fc),
                style='Module.TButton',
                padding=(10, 5)
            )
            btn.grid(row=2, column=0, sticky="ew")
            
    def on_button_click(self, frame_class):
        """Gère le clic sur un bouton de navigation."""
        self.app.show_frame(frame_class)
