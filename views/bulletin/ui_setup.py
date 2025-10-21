import tkinter as tk
from tkinter import ttk
import os

class BulletinUISetup:
    def __init__(self, frame):
        self.frame = frame
        self.style = ttk.Style()

    def setup_ui(self):
        """Configure l'interface utilisateur avec un design moderne"""
        self._setup_styles()
        self.create_widgets()

    def _setup_styles(self):
        """Configure tous les styles visuels modernes"""
        self.style.theme_use("default")
        self._define_color_palette()
        self._configure_custom_styles()

    def _define_color_palette(self):
        """Définit une palette de couleurs moderne"""
        self.frame.background_color = "#f8fafc"
        self.frame.card_color = "#ffffff"
        self.frame.text_color = "#1e293b"
        self.frame.primary_color = "#2563eb"
        self.frame.secondary_color = "#475569"
        self.frame.accent_color = "#06b6d4"
        self.frame.success_color = "#10b981"
        self.frame.warning_color = "#f59e0b"
        self.frame.error_color = "#ef4444"
        self.frame.border_color = "#e2e8f0"
        self.frame.hover_color = "#1d4ed8"

    def _configure_custom_styles(self):
        """Configure les styles personnalisés pour les widgets ttk"""
        # Styles pour les frames
        self.style.configure('Bulletin.TFrame', 
                           background=self.frame.background_color)
        
        self.style.configure('BulletinCard.TFrame',
                           background=self.frame.card_color,
                           relief='flat',
                           borderwidth=1,
                           bordercolor=self.frame.border_color)
        
        # Style pour le bouton PDF
        self.style.configure('BulletinPrimary.TButton',
                           background=self.frame.primary_color,
                           foreground='white',
                           borderwidth=0,
                           focuscolor='none',
                           font=('Segoe UI', 11, 'bold'),
                           padding=(20, 10))
        
        self.style.map('BulletinPrimary.TButton',
                     background=[('active', self.frame.hover_color),
                                ('pressed', '#1e40af')])
        
        # Appliquer le style à la frame principale
        self.frame.configure(style='Bulletin.TFrame')

    def create_widgets(self):
        """Crée et organise tous les widgets avec un design moderne"""
        self._configure_grid()
        self._create_header_section()
        main_container = self._create_main_container()
        self._create_control_section(main_container)
        self._create_bulletin_section(main_container)

    def _configure_grid(self):
        """Configure la grille principale"""
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(0, weight=0)
        self.frame.rowconfigure(1, weight=1)

    def _create_header_section(self):
        """Crée l'en-tête moderne"""
        header_frame = ttk.Frame(self.frame, style='BulletinCard.TFrame', padding="25")
        header_frame.grid(row=0, column=0, sticky="ew", padx=25, pady=(25, 15))
        header_frame.columnconfigure(1, weight=1)
        
        # Logo moderne
        self._create_modern_logo(header_frame)
        
        # Titres
        title_container = ttk.Frame(header_frame, style='BulletinCard.TFrame')
        title_container.grid(row=0, column=1, sticky="w")
        
        main_title = ttk.Label(title_container, 
                              text="Gestion des Bulletins", 
                              font=('Segoe UI', 24, 'bold'),
                              foreground=self.frame.text_color,
                              background=self.frame.card_color)
        main_title.pack(anchor="w")
        
        subtitle = ttk.Label(title_container, 
                            text="Système de gestion scolaire - Édition des bulletins",
                            font=('Segoe UI', 12),
                            foreground=self.frame.secondary_color,
                            background=self.frame.card_color)
        subtitle.pack(anchor="w", pady=(5, 0))

    def _create_modern_logo(self, parent_frame):
        """Crée un logo moderne avec icône"""
        logo_container = ttk.Frame(parent_frame, style='BulletinCard.TFrame', width=60, height=60)
        logo_container.grid(row=0, column=0, padx=(0, 20))
        logo_container.pack_propagate(False)
        
        # Canvas pour l'icône moderne
        canvas = tk.Canvas(logo_container, width=60, height=60, bg=self.frame.card_color, highlightthickness=0)
        canvas.pack()
        
        # Cercle de fond
        canvas.create_oval(5, 5, 55, 55, fill=self.frame.primary_color, outline='')
        
        # Icône de bulletin
        canvas.create_text(30, 22, text="📊", font=('Segoe UI', 16), fill='white')
        canvas.create_text(30, 42, text="Notes", font=('Segoe UI', 8, 'bold'), fill='white')

    def _create_main_container(self):
        """Crée le conteneur principal moderne"""
        main_container = ttk.Frame(self.frame, style='Bulletin.TFrame')
        main_container.grid(row=1, column=0, sticky="nsew", padx=25, pady=(0, 25))
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(1, weight=1)
        return main_container

    def _create_control_section(self, parent):
        """Crée la section de contrôle moderne"""
        control_frame = ttk.Frame(parent, style='BulletinCard.TFrame', padding="20")
        control_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        control_frame.columnconfigure(1, weight=1)
        
        # Titre de section
        section_title = ttk.Label(control_frame, 
                                 text="Sélection de l'élève",
                                 font=('Segoe UI', 16, 'bold'),
                                 foreground=self.frame.text_color,
                                 background=self.frame.card_color)
        section_title.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 15))
        
        # Contrôles
        ttk.Label(control_frame, 
                 text="Élève:",
                 font=('Segoe UI', 11, 'bold'),
                 foreground=self.frame.secondary_color,
                 background=self.frame.card_color).grid(row=1, column=0, sticky="w", padx=(0, 10), pady=5)
        
        self.frame.eleve_combo = ttk.Combobox(control_frame, 
                                             textvariable=self.frame.eleve_var, 
                                             state="readonly", 
                                             width=45,
                                             font=('Segoe UI', 11),
                                             height=15)
        self.frame.eleve_combo.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        self.frame.eleve_combo.bind("<<ComboboxSelected>>", self.frame.event_handler.on_eleve_selected)
        
        # Bouton PDF moderne
        generate_pdf_button = ttk.Button(control_frame, 
                                        text="📄 Générer PDF",
                                        command=self.frame.event_handler.generate_bulletin_pdf,
                                        style='BulletinPrimary.TButton')
        generate_pdf_button.grid(row=1, column=2, padx=(15, 0), pady=5)
        
        return control_frame

    def _create_bulletin_section(self, parent):
        """Crée la section d'affichage du bulletin moderne"""
        bulletin_container = ttk.Frame(parent, style='Bulletin.TFrame')
        bulletin_container.grid(row=1, column=0, sticky="nsew")
        bulletin_container.columnconfigure(0, weight=1)
        bulletin_container.rowconfigure(0, weight=1)
        
        self.frame.bulletin_frame = ttk.Frame(bulletin_container, style='BulletinCard.TFrame', padding="0")
        self.frame.bulletin_frame.grid(row=0, column=0, sticky="nsew")
        self.frame.bulletin_frame.columnconfigure(0, weight=1)
        self.frame.bulletin_frame.rowconfigure(0, weight=1)
        
        # Message initial
        initial_container = ttk.Frame(self.frame.bulletin_frame, style='BulletinCard.TFrame', padding=40)
        initial_container.pack(fill="both", expand=True)
        
        icon_label = ttk.Label(initial_container,
                              text="📊",
                              font=('Segoe UI', 48),
                              foreground=self.frame.secondary_color,
                              background=self.frame.card_color)
        icon_label.pack(pady=(0, 20))
        
        message_label = ttk.Label(initial_container,
                                 text="Veuillez sélectionner un élève pour afficher son bulletin",
                                 font=('Segoe UI', 14),
                                 foreground=self.frame.secondary_color,
                                 background=self.frame.card_color)
        message_label.pack(pady=(0, 10))
        
        hint_label = ttk.Label(initial_container,
                              text="Utilisez le menu déroulant ci-dessus pour choisir un élève",
                              font=('Segoe UI', 11),
                              foreground=self.frame.border_color,
                              background=self.frame.card_color)
        hint_label.pack()