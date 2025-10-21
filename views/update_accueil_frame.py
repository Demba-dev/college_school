# views/update_accueil_frame.py
import tkinter as tk
from tkinter import ttk
from .base_frame import BaseFrame

class UpdateAccueilFrame(BaseFrame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, app)
        
    def setup_ui(self):
        """Configure l'interface utilisateur de la page d'accueil des mises à jour."""
        self.create_widgets()

    def load_data(self):
        """Pas de données à charger pour cette page."""
        pass
        
    def create_widgets(self):
        """Crée les widgets pour la page d'accueil des mises à jour."""
        # Container principal avec padding
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Header avec titre et description
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill='x', pady=(0, 30))
        
        # Titre principal
        title_label = ttk.Label(
            header_frame, 
            text="Modules de Mise à Jour",
            style='Title.TLabel'
        )
        title_label.pack(anchor='w', pady=(0, 8))
        
        # Description
        desc_label = ttk.Label(
            header_frame,
            text="Gérez et mettez à jour les données de votre établissement"
        )
        desc_label.pack(anchor='w')
        
        # Grille des modules
        modules_grid = ttk.Frame(main_container)
        modules_grid.pack(fill='both', expand=True)
        
        # Configuration de la grille responsive
        for i in range(3):
            modules_grid.columnconfigure(i, weight=1, uniform='col')
        for i in range(2):
            modules_grid.rowconfigure(i, weight=1, uniform='row')
        
        # Données des modules avec icônes et couleurs
        modules_data = [
            ("👨‍👩‍👧‍👦", "Mis à Jour des Familles", "UpdateFamilleFrame", "Modifier les informations des Familles", "#ef4444"),
            ("👨‍🏫", "Mis à Jour des Enseignants", "UpdateEnseignantFrame", "Modifier les informations des enseignants", "#f59e0b"),
            ("🏫", "Mis à Jour des Classes", "UpdateClasseFrame", "Modifier les informations des classes", "#10b981"),
            ("📝", "Attribution des Notes", "AttributionNoteFrame", "Ajouter ou modifier les notes des élèves", "#8b5cf6"),
            ("📊", "Bulletins des Notes", "BulletinFrame", "Générer et consulter les bulletins", "#06b6d4"),
        ]
        
        # Création des cartes de modules
        for i, (icon, title, frame_class_name, description, color) in enumerate(modules_data):
            row = i // 3
            col = i % 3
            
            card = self.create_module_card(
                modules_grid, icon, title, description, color, frame_class_name
            )
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
    
    def create_module_card(self, parent, icon, title, description, color, frame_class_name):
        """Crée une carte de module en utilisant les styles de l'application."""
        card = ttk.Frame(parent, style='Card.TFrame', cursor="hand2")
        
        # Contenu de la carte
        content_frame = ttk.Frame(card, style='Surface.TFrame', padding=20)
        content_frame.pack(fill='both', expand=True)
        
        # Header
        header_frame = ttk.Frame(content_frame, style='Surface.TFrame')
        header_frame.pack(fill='x', pady=(0, 12))
        
        canvas = tk.Canvas(header_frame, width=40, height=40, bg=self.app.style.lookup('TFrame', 'background'), highlightthickness=0)
        canvas.pack(side='left')
        canvas.create_oval(2, 2, 38, 38, fill=color, outline='')
        canvas.create_text(20, 20, text=icon, fill='white', font=('Segoe UI', 12, 'bold'))
        
        # Titre
        title_label = ttk.Label(
            header_frame, 
            text=title, 
            style='Surface.TLabel', 
            font=('Segoe UI', 14, 'bold'),
            wraplength=180  # Permet au texte de passer à la ligne
        )
        title_label.pack(side='left', padx=12, fill='x', expand=True)
        
        # Description
        desc_label = ttk.Label(content_frame,
                              text=description,
                              style='Surface.TLabel',
                              wraplength=220,
                              justify='left')
        desc_label.pack(fill='x', pady=(0, 16))
        
        # Bouton
        btn = ttk.Button(content_frame,
                        text="Accéder",
                        command=lambda fcn=frame_class_name: self.load_frame_dynamically(fcn))
        btn.pack(side='right')

        # Lier le clic à toute la carte
        for widget in [card, content_frame, header_frame, canvas, title_label, desc_label]:
            widget.bind("<Button-1>", lambda e, fcn=frame_class_name: self.load_frame_dynamically(fcn))

        return card
    
    def load_frame_dynamically(self, frame_class_name):
        """Charge une frame dynamiquement pour éviter les imports circulaires"""
        try:
            print(f"Chargement de la frame de mise à jour: {frame_class_name}")
            
            if frame_class_name == "AttributionNoteFrame":
                from views.attribution_note_frame import AttributionNoteFrame
                self.app.show_frame(AttributionNoteFrame)
            elif frame_class_name == "BulletinFrame":
                from views.bulletin_frame import BulletinFrame
                self.app.show_frame(BulletinFrame)
            elif frame_class_name == "UpdateClasseFrame":
                from views.update_classe_frame import UpdateClasseFrame
                self.app.show_frame(UpdateClasseFrame)
            elif frame_class_name == "UpdateEnseignantFrame":
                from views.update_enseignant_frame import UpdateEnseignantFrame
                self.app.show_frame(UpdateEnseignantFrame)
            elif frame_class_name == "UpdateFamilleFrame":
                from views.update_famille_frame import UpdateFamilleFrame
                self.app.show_frame(UpdateFamilleFrame)
            else:
                print(f"Frame de mise à jour non reconnue: {frame_class_name}")
                
        except ImportError as e:
            print(f"Erreur d'import pour {frame_class_name}: {e}")
            self.show_error_message(f"Module {frame_class_name} non disponible")
        except Exception as e:
            print(f"Erreur inattendue avec {frame_class_name}: {e}")
            import traceback
            traceback.print_exc()
    
    def show_error_message(self, message):
        """Affiche un message d'erreur temporaire"""
        error_label = ttk.Label(self, 
                               text=message, 
                               foreground='red',
                               background='#f8fafc',
                               font=('Segoe UI', 10))
        error_label.place(relx=0.5, rely=0.9, anchor='center')
        # Supprimer le message après 3 secondes
        self.after(3000, error_label.destroy)
