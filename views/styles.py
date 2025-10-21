import tkinter as tk
from tkinter import ttk

class AppStyles:
    """Classe centralisée pour la gestion des styles de l'application."""
    
    # Charte graphique
    COLORS = {
        'background': "#F5F7FA",
        'text': "#333333",
        'accent': "#011502",
        'accent_hover': "#000c01",
        'surface': "#FFFFFF",
        'border': "#E0E6ED",
        'text_secondary': "#6B7280",
        'white': "#FFFFFF"
    }

    FONT_FAMILY = 'Segoe UI'
    
    @staticmethod
    def configure():
        """Configure et retourne l'objet style global pour l'application."""
        style = ttk.Style()
        style.theme_use('default')

        AppStyles._configure_base(style)
        AppStyles._configure_typography(style)
        AppStyles._configure_buttons(style)
        AppStyles._configure_forms(style)
        AppStyles._configure_treeview(style)
        AppStyles._configure_notebook(style)
        
        return style

    @staticmethod
    def _configure_base(style):
        """Configure les styles de base et les conteneurs."""
        style.configure('TFrame', background=AppStyles.COLORS['background'])
        style.configure('Card.TFrame', background=AppStyles.COLORS['surface'], relief='solid', borderwidth=1, bordercolor=AppStyles.COLORS['border'])

    @staticmethod
    def _configure_typography(style):
        """Configure les styles pour les labels de texte."""
        style.configure('TLabel', 
                        background=AppStyles.COLORS['background'], 
                        foreground=AppStyles.COLORS['text'],
                        font=(AppStyles.FONT_FAMILY, 10))
        
        style.configure('Surface.TLabel', background=AppStyles.COLORS['surface'])

        style.configure('Title.TLabel',
                       font=(AppStyles.FONT_FAMILY, 18, 'bold'))
    
        style.configure('Form.TLabel',
                       font=(AppStyles.FONT_FAMILY, 10),
                       background=AppStyles.COLORS['surface'])

    @staticmethod
    def _configure_buttons(style):
        """Configure les styles des boutons."""
        style.configure('TButton',
                       font=(AppStyles.FONT_FAMILY, 10, 'bold'),
                       background=AppStyles.COLORS['accent'],
                       foreground=AppStyles.COLORS['white'],
                       borderwidth=0,
                       padding=(12, 6),
                       cursor="hand2")
        style.map('TButton',
                 background=[('active', AppStyles.COLORS['accent_hover'])])

    @staticmethod
    def _configure_forms(style):
        """Configure les styles pour les champs de formulaire."""
        style.configure('TEntry',
                       fieldbackground=AppStyles.COLORS['surface'],
                       foreground=AppStyles.COLORS['text'],
                       borderwidth=1,
                       relief='solid',
                       bordercolor=AppStyles.COLORS['border'],
                       padding=6)
        
        style.configure('TCombobox',
                       fieldbackground=AppStyles.COLORS['surface'],
                       foreground=AppStyles.COLORS['text'],
                       arrowcolor=AppStyles.COLORS['accent'],
                       bordercolor=AppStyles.COLORS['border'],
                       padding=6)
        style.map('TCombobox',
                  fieldbackground=[('readonly', AppStyles.COLORS['surface'])])


    @staticmethod
    def _configure_treeview(style):
        """Configure le style global pour les Treeviews."""
        style.configure('Treeview',
                       background=AppStyles.COLORS['surface'],
                       fieldbackground=AppStyles.COLORS['surface'],
                       foreground=AppStyles.COLORS['text'],
                       rowheight=28,
                       borderwidth=1,
                       relief='solid',
                       bordercolor=AppStyles.COLORS['border'])
        
        style.configure('Treeview.Heading',
                       font=(AppStyles.FONT_FAMILY, 11, 'bold'),
                       background=AppStyles.COLORS['accent'],
                       foreground=AppStyles.COLORS['white'],
                       relief='flat')
        style.map('Treeview.Heading', background=[('active', AppStyles.COLORS['accent_hover'])])


    @staticmethod
    def _configure_notebook(style):
        """Configure le style pour les onglets (Notebook)."""
        style.configure('TNotebook', background=AppStyles.COLORS['background'], borderwidth=0)
        style.configure('TNotebook.Tab', 
                        font=(AppStyles.FONT_FAMILY, 10),
                        padding=[10, 5],
                        background=AppStyles.COLORS['background'],
                        borderwidth=0)
        style.map('TNotebook.Tab',
                  background=[("selected", AppStyles.COLORS['surface'])],
                  foreground=[("selected", AppStyles.COLORS['accent'])])

# Remplacer l'ancienne fonction par un appel à la nouvelle classe
def configure_styles():
    return AppStyles.configure()
