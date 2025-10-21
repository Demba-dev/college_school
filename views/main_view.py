import tkinter as tk
from tkinter import ttk

# Import des modules de refactorisation
from views.styles import configure_styles
from views.navigation import create_sidebar

# Import de la frame par défaut à afficher
from views.accueil_frame import AccueilFrame

class MainView(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Application de Gestion Scolaire")
        self.geometry("1200x800")
        self.minsize(900, 600)

        # Configuration des styles via le module externe
        self.style = configure_styles()

        # Création de la barre latérale via le module externe
        self.sidebar = create_sidebar(self, self.show_frame)

        # Conteneur pour la zone de contenu principale
        self.content_frame = ttk.Frame(self, style='Content.TFrame')
        self.content_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        self.current_frame = None

        # Afficher la première frame par défaut
        self.show_frame(AccueilFrame)

    def show_frame(self, frame_class):
        """
        Affiche la frame spécifiée et masque la frame actuellement affichée.
        """
        if self.current_frame:
            self.current_frame.destroy()

        # Crée la nouvelle frame
        new_frame = frame_class(self.content_frame, self)
        new_frame.pack(fill="both", expand=True)
        
        if hasattr(new_frame, 'load_data'):
            new_frame.load_data()

        self.current_frame = new_frame
        self.update_idletasks()
