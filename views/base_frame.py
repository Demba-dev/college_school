import tkinter as tk
from tkinter import ttk

class BaseFrame(ttk.Frame):
    """
    Classe de base pour toutes les frames de contenu de l'application.
    Fournit des méthodes communes et une structure de base.
    """
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller # Référence à la MainView pour la navigation ou les états globaux

        # Configuration de la frame pour s'étendre
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Définir une couleur de fond par défaut pour toutes les frames
        self.bg_color = '#f0f0f0' # Couleur gris clair par défaut

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        """
        Méthode abstraite pour configurer les widgets spécifiques à chaque frame.
        Doit être implémentée par les classes dérivées.
        """
        raise NotImplementedError("La méthode 'setup_ui' doit être implémentée par les classes dérivées.")

    def load_data(self):
        """
        Méthode abstraite pour charger les données de la base de données
        et les afficher dans la frame.
        Doit être implémentée par les classes dérivées.
        """
        raise NotImplementedError("La méthode 'load_data' doit être implémentée par les classes dérivées.")

    def refresh_data(self):
        """
        Méthode pour rafraîchir les données. Peut être appelée après une modification.
        """
        self.load_data()
        print(f"Données rafraîchies pour {self.__class__.__name__}")
