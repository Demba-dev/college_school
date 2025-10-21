# views/bulletin/ui_setup.py
"""
Module pour la configuration de l'interface utilisateur de la frame des bulletins.
"""

import tkinter as tk
from tkinter import ttk
import os

class BulletinUISetup:
    """Classe pour configurer l'interface utilisateur de BulletinFrame."""
    
    def __init__(self, frame):
        """
        Initialise le configurateur de l'interface utilisateur.
        
        Args:
            frame: L'instance de BulletinFrame à configurer.
        """
        self.frame = frame
        self.style = ttk.Style()

    def setup_ui(self):
        """Configure l'interface utilisateur avec un design professionnel."""
        self._setup_styles()
        self.create_widgets()

    def _setup_styles(self):
        """Configure tous les styles visuels utilisés dans cette frame."""
        self.style.theme_use("default")
        self._define_color_palette()
        self._configure_frame_styles()
        self._configure_label_styles()
        self._configure_button_styles()
        self._configure_treeview_styles()
        self._configure_labelframe_styles()

    def _define_color_palette(self):
        """Définit la palette de couleurs utilisée dans l'application."""
        self.frame.background_color = "#F5F7FA"
        self.frame.card_color = "#FFFFFF"
        self.frame.text_color = "#2D3748"
        self.frame.primary_color = "#4A5568"
        self.frame.hover_color = "#2D3748"
        self.frame.border_color = "#E2E8F0"
        self.frame.accent_color = "#3182CE"
        self.frame.success_color = "#38A169"

    def _configure_frame_styles(self):
        """Configure les styles pour les frames."""
        self.style.configure('TFrame', background=self.frame.background_color)
        self.frame.configure(style='TFrame')
        self.style.configure('Content.TFrame', 
                            background=self.frame.card_color, 
                            relief='solid', 
                            borderwidth=1, 
                            bordercolor=self.frame.border_color)

    def _configure_label_styles(self):
        """Configure les styles pour les différents types de labels."""
        self.style.configure('Header.TLabel', 
                            font=('Helvetica', 20, 'bold'), 
                            background=self.frame.background_color, 
                            foreground=self.frame.text_color)
        self.style.configure('Subheader.TLabel', 
                            font=('Helvetica', 14, 'bold'), 
                            background=self.frame.background_color, 
                            foreground=self.frame.text_color)
        self.style.configure('Info.TLabel', 
                            font=('Helvetica', 11), 
                            background=self.frame.background_color, 
                            foreground=self.frame.text_color)

    def _configure_button_styles(self):
        """Configure les styles pour les différents types de boutons."""
        self.style.configure('Action.TButton', 
                            font=('Helvetica', 10, 'bold'), 
                            background=self.frame.primary_color, 
                            foreground='white')
        self.style.map('Action.TButton', 
                      background=[('active', self.frame.hover_color)], 
                      relief=[('pressed', 'sunken')])
        self.style.configure('Primary.TButton', 
                            font=('Helvetica', 10, 'bold'), 
                            background=self.frame.accent_color, 
                            foreground='white')
        self.style.map('Primary.TButton', 
                      background=[('active', '#2C5282')], 
                      relief=[('pressed', 'sunken')])

    def _configure_treeview_styles(self):
        """Configure les styles pour les tableaux (Treeview)."""
        self.style.configure("Custom.Treeview", 
                            background=self.frame.card_color, 
                            fieldbackground=self.frame.card_color, 
                            foreground=self.frame.text_color, 
                            rowheight=30, 
                            borderwidth=0)
        # Style pour les lignes alternées (style zébré)
        self.style.configure("oddrow", background="#F0F4F8")
        self.style.configure("evenrow", background=self.frame.card_color)
        self.style.configure("Custom.Treeview.Heading", 
                            font=('Helvetica', 11, 'bold'), 
                            background=self.frame.primary_color, 
                            foreground='white', 
                            relief="flat")
        self.style.map("Custom.Treeview.Heading", 
                      background=[('active', self.frame.hover_color)],
                      foreground=[('active', 'white')])

    def _configure_labelframe_styles(self):
        """Configure les styles pour les LabelFrame."""
        self.style.layout('Content.TLabelFrame', [
            ('LabelFrame.border', {'sticky': 'nswe', 'children': [
                ('LabelFrame.padding', {'sticky': 'nswe', 'children': [
                    ('LabelFrame.label', {'sticky': 'nw', 'side': 'top'})
                ]})
            ]})
        ])
        self.style.configure('Content.TLabelFrame', 
                            background=self.frame.card_color, 
                            foreground=self.frame.text_color, 
                            font=('Helvetica', 12, 'bold'), 
                            relief='flat', 
                            borderwidth=0, 
                            bordercolor=self.frame.border_color)
        self.style.configure('Content.TLabelFrame.Label', 
                            background=self.frame.card_color, 
                            foreground=self.frame.text_color, 
                            font=('Helvetica', 12, 'bold'))

    def create_widgets(self):
        """Crée et organise tous les widgets de l'interface utilisateur."""
        self._configure_grid()
        self._create_header_section()
        main_container = self._create_main_container()
        self._create_control_section(main_container)
        self._create_bulletin_section(main_container)

    def _configure_grid(self):
        """Configure la grille principale de la frame."""
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(0, weight=0)
        self.frame.rowconfigure(1, weight=1)

    def _create_header_section(self):
        """Crée la section d'en-tête avec logo et titre."""
        header_frame = ttk.Frame(self.frame, style='TFrame', padding="15")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 15))
        header_frame.columnconfigure(1, weight=1)
        self._load_logo(header_frame)
        app_title = ttk.Label(header_frame, text="Gestion des Bulletins", style='Header.TLabel')
        app_title.grid(row=0, column=1, sticky="w")
        app_subtitle = ttk.Label(header_frame, text="Collège Victor Hugo - Année Scolaire 2023-2024", style='Info.TLabel', foreground=self.frame.primary_color)
        app_subtitle.grid(row=1, column=1, sticky="w")
        return header_frame

    def _load_logo(self, parent_frame):
        """Charge et affiche le logo de l'application."""
        try:
            logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons", "school.png")
            if os.path.exists(logo_path):
                self.frame.logo_img = tk.PhotoImage(file=logo_path).subsample(3, 3)
                logo_label = ttk.Label(parent_frame, image=self.frame.logo_img, style='TFrame')
                logo_label.grid(row=0, column=0, rowspan=2, padx=(0, 15))
        except Exception as e:
            print(f"Impossible de charger le logo: {e}")

    def _create_main_container(self):
        """Crée le conteneur principal pour le contenu."""
        main_container = ttk.Frame(self.frame, style='TFrame', padding=2)
        main_container.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 25))
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(1, weight=1)
        return main_container

    def _create_control_section(self, parent):
        """Crée la section de contrôle avec sélection d'élève et bouton PDF."""
        control_frame = ttk.Frame(parent, style='Content.TFrame', padding="15")
        control_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        control_frame.columnconfigure(1, weight=1)
        
        section_title = ttk.Label(control_frame, text="Sélection de l'élève", style='Subheader.TLabel')
        section_title.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 10))
        
        ttk.Label(control_frame, text="Élève:", style='Info.TLabel').grid(row=1, column=0, sticky="w", padx=5, pady=5)
        
        self.frame.eleve_combo = ttk.Combobox(control_frame, textvariable=self.frame.eleve_var, state="readonly", width=40, font=('Helvetica', 11))
        self.frame.eleve_combo.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.frame.eleve_combo.bind("<<ComboboxSelected>>", self.frame.event_handler.on_eleve_selected)
        
        generate_pdf_button = ttk.Button(control_frame, text="Générer Bulletin PDF", command=self.frame.event_handler.generate_bulletin_pdf, style='Primary.TButton', padding=(15, 8))
        generate_pdf_button.grid(row=1, column=2, padx=(15, 5), pady=5)
        
        return control_frame

    def _create_bulletin_section(self, parent):
        """Crée la section pour afficher le bulletin de notes."""
        self.frame.bulletin_frame = ttk.LabelFrame(parent, text="Bulletin de Notes", padding="15", style='Content.TLabelFrame')
        self.frame.bulletin_frame.grid(row=1, column=0, sticky="nsew")
        self.frame.bulletin_frame.columnconfigure(0, weight=1)
        self.frame.bulletin_frame.rowconfigure(0, weight=1)
        
        initial_message = ttk.Label(self.frame.bulletin_frame, text="Veuillez sélectionner un élève pour afficher son bulletin", style='Info.TLabel', foreground=self.frame.primary_color)
        initial_message.pack(pady=50)
