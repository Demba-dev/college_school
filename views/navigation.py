import tkinter as tk
from tkinter import ttk, PhotoImage
import os

# Importez les frames nécessaires pour la navigation
from views.accueil_frame import AccueilFrame
from views.update_accueil_frame import UpdateAccueilFrame

# Variable globale pour stocker les références d'images
IMAGES = []

def create_sidebar(parent, show_frame_callback):
    """
    Crée et configure la barre latérale de navigation avec un style amélioré.
    
    Args:
        parent (tk.Widget): Le widget parent pour la barre latérale.
        show_frame_callback (callable): La fonction à appeler pour changer de frame.
    """
    global IMAGES  # Utiliser la variable globale pour les références d'images
    IMAGES.clear()  # Nettoyer les anciennes références
    
    sidebar = ttk.Frame(parent, width=200, style='Sidebar.TFrame')
    sidebar.pack(side="left", fill="y", padx=5, pady=5)

    # --- Section Logo et Titre ---
    header_frame = ttk.Frame(sidebar, style='Sidebar.TFrame')
    header_frame.pack(pady=(10, 20))

    try:
        # Obtenir le chemin absolu du répertoire racine du projet
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(root_dir, "assets", "icons", "school.png")
        
        # Vérifier si le fichier existe
        if not os.path.exists(logo_path):
            print(f"ERREUR: Le fichier {logo_path} n'existe pas!")
        else:
            print(f"INFO: Chargement de l'image depuis {logo_path}")
            
            # Chargement correct de l'image
            logo_image = PhotoImage(file=logo_path)
            IMAGES.append(logo_image)  # Gardez la référence originale
            
            # Créer une version redimensionnée
            logo_image_small = logo_image.subsample(2, 2)
            IMAGES.append(logo_image_small)  # Gardez aussi cette référence
            
            # Utiliser l'image redimensionnée pour le label
            logo_label = ttk.Label(header_frame, image=logo_image_small, background='#334756')
            logo_label.image = logo_image_small  # pyright: ignore[reportAttributeAccessIssue] # Garder une référence explicite
            logo_label.pack(pady=5)
    except Exception as e:
        print(f"Erreur lors du chargement de l'image: {e}")
        # Afficher plus de détails sur l'erreur
        import traceback
        traceback.print_exc()

    ttk.Label(header_frame, text="Gestion Scolaire",
              font=('Helvetica', 16, 'bold'),
              foreground='white',
              background='#334756').pack()

    # --- Séparateur ---
    ttk.Separator(sidebar, orient='horizontal').pack(fill='x', padx=10, pady=10)

    # --- Section Navigation ---
    nav_frame = ttk.Frame(sidebar, style='Sidebar.TFrame')
    nav_frame.pack(fill='x', expand=False)

    buttons_data = [
        ("Accueil", "assets/icons/school.png", AccueilFrame),
        ("Mise à jour", "assets/icons/school.png", UpdateAccueilFrame),
    ]

    for text, icon_path, frame_class in buttons_data:
        icon = None
        try:
            icon_full_path = os.path.join(root_dir, icon_path)
            if os.path.exists(icon_full_path):
                print(f"INFO: Chargement de l'icône depuis {icon_full_path}")
                
                # Chargement correct de l'icône
                icon_original = PhotoImage(file=icon_full_path)
                IMAGES.append(icon_original)  # Garder la référence originale
                
                # Créer une version redimensionnée
                icon = icon_original.subsample(4, 4)
                IMAGES.append(icon)  # Garder la référence redimensionnée
            else:
                print(f"AVERTISSEMENT: L'icône {icon_full_path} n'existe pas")
        except tk.TclError as e:
            print(f"Erreur de chargement de l'icône {icon_path}: {e}")

        button_args = {
            "text": text,
            "command": lambda fc=frame_class: show_frame_callback(fc),
            "style": 'Sidebar.TButton'
        }
        if icon:
            button_args["image"] = icon
            button_args["compound"] = 'left'

        button = ttk.Button(nav_frame, **button_args)
        button.image = icon  # pyright: ignore[reportAttributeAccessIssue] # Garder une référence explicite
        button.pack(fill="x", pady=5, padx=10)

    # --- Section Footer ---
    footer_frame = ttk.Frame(sidebar, style='Sidebar.TFrame')
    footer_frame.pack(side='bottom', fill='x', pady=10)

    ttk.Label(footer_frame, text="© 2024 Gestion Scolaire",
              font=('Helvetica', 8),
              foreground='#a0a0a0',
              background='#334756').pack()
    
    return sidebar
