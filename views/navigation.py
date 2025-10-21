import tkinter as tk
from tkinter import ttk
import os

from views.accueil_frame import AccueilFrame
from views.update_accueil_frame import UpdateAccueilFrame

IMAGES = []

def create_sidebar(parent, show_frame_callback):
    """Crée une barre latérale moderne avec un style épuré."""
    global IMAGES
    IMAGES.clear()

    # Couleurs et polices
    BG_COLOR = "#F5F7FA"
    TEXT_COLOR = "#333333"
    ACCENT_COLOR = "#011502"
    HOVER_COLOR = "#E0E6ED"
    FONT_NORMAL = ('Segoe UI', 11)
    FONT_BOLD = ('Segoe UI', 12, 'bold')
    FONT_TITLE = ('Segoe UI', 16, 'bold')

    # Style pour les widgets
    style = ttk.Style()
    style.configure('Sidebar.TFrame', background=BG_COLOR)
    style.configure('Sidebar.TButton',
                    font=FONT_NORMAL,
                    foreground=TEXT_COLOR,
                    background=BG_COLOR,
                    borderwidth=0,
                    padding=(10, 8),
                    anchor='w')
    style.map('Sidebar.TButton',
              background=[('active', HOVER_COLOR)],
              foreground=[('active', ACCENT_COLOR)])

    # Frame principale de la sidebar
    sidebar = ttk.Frame(parent, width=280, style='Sidebar.TFrame')
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    # Header
    header_frame = ttk.Frame(sidebar, style='Sidebar.TFrame')
    header_frame.pack(fill='x', pady=(25, 20), padx=20)

    logo_canvas = tk.Canvas(header_frame, width=40, height=40, bg=BG_COLOR, highlightthickness=0)
    logo_canvas.pack(side='left', padx=(0, 12))
    logo_canvas.create_oval(2, 2, 38, 38, fill=ACCENT_COLOR, outline='')
    logo_canvas.create_text(20, 20, text="GS", fill='white', font=FONT_BOLD)

    title_label = ttk.Label(header_frame,
                           text="Gestion Scolaire",
                           font=FONT_TITLE,
                           foreground=TEXT_COLOR,
                           background=BG_COLOR)
    title_label.pack(side='left')

    # Séparateur
    ttk.Separator(sidebar, orient='horizontal').pack(fill='x', padx=20, pady=15)

    # Navigation
    nav_frame = ttk.Frame(sidebar, style='Sidebar.TFrame')
    nav_frame.pack(fill='x', padx=15)

    nav_items = [
        ("🏠  Accueil", AccueilFrame),
        ("🔄  Mise à jour", UpdateAccueilFrame),
    ]

    for text, frame_class in nav_items:
        btn = ttk.Button(nav_frame,
                        text=text,
                        command=lambda fc=frame_class: show_frame_callback(fc),
                        style='Sidebar.TButton',
                        cursor="hand2")
        btn.pack(fill='x', pady=3)

    # Espace flexible
    ttk.Frame(sidebar, style='Sidebar.TFrame').pack(fill='both', expand=True)

    # Footer
    footer_frame = ttk.Frame(sidebar, style='Sidebar.TFrame')
    footer_frame.pack(fill='x', side='bottom', pady=15, padx=20)

    version_label = ttk.Label(footer_frame,
                             text="v2.0.0",
                             font=('Segoe UI', 9),
                             foreground='#6B7280',
                             background=BG_COLOR)
    version_label.pack(side='left')

    copyright_label = ttk.Label(footer_frame,
                               text="© 2024",
                               font=('Segoe UI', 9),
                               foreground='#6B7280',
                               background=BG_COLOR)
    copyright_label.pack(side='right')

    return sidebar
