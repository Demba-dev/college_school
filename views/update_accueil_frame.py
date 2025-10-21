# views/update_accueil_frame.py
import tkinter as tk
from tkinter import ttk
from .base_frame import BaseFrame

# Import des frames pour la navigation
from views.update_classe_frame import UpdateClasseFrame
from views.update_enseignant_frame import UpdateEnseignantFrame
from views.update_famille_frame import UpdateFamilleFrame
from views.attribution_note_frame import AttributionNoteFrame
from views.bulletin_frame import BulletinFrame

class UpdateAccueilFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)
        
    def setup_ui(self):
        """Configure l'interface utilisateur de la page d'accueil des mises à jour."""
        style = ttk.Style()

        # Palette de couleurs
        self.background_color = "#F0F0F0"
        self.card_color = "#FFFFFF"
        self.text_color = "#333333"
        self.primary_color = "#6c757d"
        self.hover_color = "#5a6268"

        # Configuration des styles
        style.configure('Accueil.TFrame', background=self.background_color)
        style.configure('AccueilTitle.TLabel', font=('Helvetica', 24, 'bold'), foreground=self.text_color, background=self.background_color)
        style.configure('AccueilDesc.TLabel', font=('Helvetica', 14), foreground=self.primary_color, background=self.background_color)
        style.configure('ModuleCard.TFrame', background=self.card_color, relief='solid', borderwidth=1, bordercolor="#E0E0E0")
        style.configure('Module.TButton', font=('Helvetica', 12, 'bold'), background=self.primary_color, foreground='white', borderwidth=0, focuscolor=self.primary_color, focusthickness=0)
        style.map('Module.TButton', background=[('active', self.hover_color)], relief=[('pressed', 'sunken')])
        style.configure('ModuleDesc.TLabel', font=('Helvetica', 10), foreground=self.text_color, background=self.card_color)
        
        self.configure(style='Accueil.TFrame')
        self.create_widgets()

    def load_data(self):
        """Pas de données à charger pour cette page."""
        pass
        
    def create_widgets(self):
        """Crée les widgets pour la page d'accueil des mises à jour."""
        title_label = ttk.Label(self, text="Modules de Mise à Jour", style='AccueilTitle.TLabel')
        title_label.pack(pady=(50, 10))
        
        description = ttk.Label(self, text="Sélectionnez un module pour effectuer des mises à jour", style='AccueilDesc.TLabel')
        description.pack(pady=(0, 50))
        
        main_container = ttk.Frame(self, style='Accueil.TFrame')
        main_container.pack(fill="both", expand=True)

        buttons_frame = ttk.Frame(main_container, style='Accueil.TFrame')
        buttons_frame.pack()
        
        for i in range(3):
            buttons_frame.columnconfigure(i, weight=1)
        
        buttons_data = [
            ("Attribution des Notes", AttributionNoteFrame, "Ajouter ou modifier les notes"),
            ("Bulletins de Notes", BulletinFrame, "Générer et consulter les bulletins"),
            ("Mise à jour Classes", UpdateClasseFrame, "Modifier les informations des classes"),
            ("Mise à jour Enseignants", UpdateEnseignantFrame, "Modifier les informations des enseignants"),
            ("Mise à jour Familles", UpdateFamilleFrame, "Modifier les informations des familles"),
        ]
        
        for i, (text, frame_class, description) in enumerate(buttons_data):
            row = i // 3
            col = i % 3
            
            button_container = ttk.Frame(buttons_frame, style='ModuleCard.TFrame', padding=20)
            button_container.grid(row=row, column=col, padx=20, pady=20, sticky="nsew")
            button_container.columnconfigure(0, weight=1)

            title_module = ttk.Label(button_container, text=text, font=('Helvetica', 14, 'bold'), background=self.card_color, foreground=self.text_color)
            title_module.grid(row=0, column=0, pady=(0, 10), sticky="ew")

            desc_label = ttk.Label(button_container, text=description, style='ModuleDesc.TLabel', wraplength=180, justify="center")
            desc_label.grid(row=1, column=0, pady=(0, 20), sticky="ew")

            btn = ttk.Button(button_container, text="Accéder", command=lambda fc=frame_class: self.app.show_frame(fc), style='Module.TButton', padding=(10, 5))
            btn.grid(row=2, column=0, sticky="ew")
