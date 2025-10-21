# views/bulletin_frame.py
"""
Module principal pour la gestion et l'affichage des bulletins scolaires.
"""

import tkinter as tk
from tkinter import ttk

# Imports des modules internes
from .base_frame import BaseFrame
from models.eleve import Eleve
from .bulletin.ui_setup import BulletinUISetup
from .bulletin.event_handler import BulletinEventHandler
from .bulletin.display_handler import BulletinDisplayHandler

class BulletinFrame(BaseFrame):
    """
    Frame pour l'affichage et la gestion des bulletins de notes.
    """
    
    def __init__(self, parent, app):
        """
        Initialise la frame des bulletins.
        
        Args:
            parent: Widget parent dans lequel cette frame sera placée.
            app: Instance principale de l'application.
        """
        self.app = app
        
        # Déclaration des attributs et initialisation des gestionnaires AVANT l'appel super()
        # pour qu'ils soient disponibles lorsque setup_ui() est appelé par BaseFrame.
        self.eleve_var = tk.StringVar()
        self.eleve_combo = None
        self.bulletin_frame = None
        self.notes_tree = None
        self.logo_img = None
        
        self.ui_setup = BulletinUISetup(self)
        self.event_handler = BulletinEventHandler(self)
        self.display_handler = BulletinDisplayHandler(self)

        # L'appel à super().__init__ déclenchera self.setup_ui()
        super().__init__(parent, app)
        
        # Le chargement des données se fait après la construction de l'UI.
        self.load_eleves()
    
    def setup_ui(self):
        """Configure l'interface utilisateur en utilisant le gestionnaire dédié."""
        self.ui_setup.setup_ui()
    
    def load_data(self):
        """Charge les données nécessaires pour le bulletin."""
        self.load_eleves()
    
    def load_eleves(self):
        """Charge la liste des élèves dans la combobox."""
        if self.eleve_combo:
            eleves = Eleve.get_all()
            eleve_options = [f"{eleve.prenom_eleve} {eleve.nom_eleve} (ID: {eleve.numero_eleve})" for eleve in eleves]
            self.eleve_combo['values'] = eleve_options
