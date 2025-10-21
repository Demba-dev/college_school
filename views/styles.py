from tkinter import ttk

def configure_styles():
    """
    Configure les styles personnalisés pour l'application.
    Retourne une instance de ttk.Style configurée.
    """
    style = ttk.Style()

    # Style général des frames
    style.configure('TFrame', background='#f0f0f0') # Fond plus clair pour le contenu
    style.configure('Sidebar.TFrame', background='#334756')
    style.configure('Content.TFrame', background='#f0f0f0')

    # Style des boutons de navigation
    style.configure('Sidebar.TButton',
                         font=('Helvetica', 12, 'bold'),
                         foreground='white',
                         background='#476274',
                         padding=[10, 10],
                         relief='flat')
    style.map('Sidebar.TButton',
                   background=[('active', '#5A809E'), ('pressed', '#3C5260')])

    # Style des titres de section
    style.configure('ContentTitle.TLabel',
                         font=('Helvetica', 18, 'bold'),
                         foreground='#333333',
                         background='#f0f0f0',
                         padding=[10, 0, 10, 5])

    # Style des labels généraux dans le contenu
    style.configure('TLabel', background='#f0f0f0', foreground='#333333', font=('Helvetica', 10))

    # Style des Treeview (pour les listes)
    style.configure('Treeview',
                         font=('Helvetica', 10),
                         rowheight=25,
                         background='#ffffff',
                         foreground='#333333',
                         fieldbackground='#ffffff')
    style.map('Treeview',
                   background=[('selected', '#a8d1ff')])
    style.configure('Treeview.Heading',
                         font=('Helvetica', 10, 'bold'),
                         background='#476274',
                         foreground='white',
                         relief='flat')
    style.map('Treeview.Heading',
                   background=[('active', '#5A809E')])
    
    # --- Nouveaux styles pour les cartes de l'accueil ---
    style.configure('Card.TFrame', background='white', relief='raised', borderwidth=1)
    style.configure('Card.Header.TLabel', font=('Helvetica', 12, 'bold'), background='white')
    style.configure('Card.Body.TLabel', font=('Helvetica', 10), background='white')
    style.configure('Card.TButton', font=('Helvetica', 10, 'bold'), background='#3498DB', foreground='white')
    style.map('Card.TButton',
                   background=[('active', '#2980B9')])

    return style
