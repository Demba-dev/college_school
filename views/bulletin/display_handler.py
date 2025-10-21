# views/bulletin/display_handler.py
"""
Module pour la gestion de l'affichage du bulletin.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from models.bulletin_note import BulletinNote

class BulletinDisplayHandler:
    """Classe pour gérer l'affichage du bulletin."""
    
    def __init__(self, frame):
        """
        Initialise le gestionnaire d'affichage.
        
        Args:
            frame: L'instance de BulletinFrame.
        """
        self.frame = frame

    def display_bulletin(self, eleve_id):
        """Affiche le bulletin de l'élève sélectionné."""
        for widget in self.frame.bulletin_frame.winfo_children():
            widget.destroy()
            
        try:
            bulletin = BulletinNote(eleve_id)
            data = bulletin.get_bulletin_data()
            
            if not data:
                self._display_no_data_message()
                return
                
            bulletin_container = self._create_bulletin_container()
            self._create_student_info_section(bulletin_container, data)
            self._create_grades_section(bulletin_container, data)
            self._create_footer_section(bulletin_container, data)
            
        except ValueError as ve:
            messagebox.showerror("Erreur", str(ve))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la préparation du bulletin: {str(e)}")

    def _display_no_data_message(self):
        """Affiche un message quand aucune donnée n'est disponible."""
        message_label = ttk.Label(self.frame.bulletin_frame, 
                                 text="Aucune donnée de bulletin trouvée pour cet élève.", 
                                 font=('Helvetica', 12), 
                                 foreground="#E53E3E")
        message_label.pack(pady=50)

    def _create_bulletin_container(self):
        """Crée le conteneur principal pour le bulletin."""
        bulletin_container = ttk.Frame(self.frame.bulletin_frame, style='TFrame')
        bulletin_container.pack(fill="both", expand=True)
        return bulletin_container

    def _create_student_info_section(self, parent, data):
        """Crée la section d'informations sur l'élève."""
        header_container = ttk.Frame(parent, style='TFrame')
        header_container.pack(fill="x", padx=10, pady=10)
        
        info_frame = ttk.Frame(header_container, style='Content.TFrame', padding=15)
        info_frame.pack(fill="x")
        info_frame.columnconfigure(0, weight=1)
        info_frame.columnconfigure(1, weight=1)
        
        self._create_student_details(info_frame, data, 0)
        self._create_family_details(info_frame, data, 1)

    def _create_student_details(self, parent, data, column):
        """Crée la section des détails de l'élève."""
        eleve_info = ttk.Frame(parent, style='TFrame')
        eleve_info.grid(row=0, column=column, sticky="w", padx=(0, 10))
        
        ttk.Label(eleve_info, text=f"Élève: {data['eleve']['prenom']} {data['eleve']['nom']}", font=("Helvetica", 14, "bold"), foreground=self.frame.text_color).pack(anchor="w", pady=2)
        ttk.Label(eleve_info, text=f"Classe: {data['classe']['nom']}", font=("Helvetica", 12), foreground=self.frame.text_color).pack(anchor="w", pady=2)
        ttk.Label(eleve_info, text=f"Année scolaire: {data['classe']['annee_scolaire']}", font=("Helvetica", 12), foreground=self.frame.text_color).pack(anchor="w", pady=2)
        ttk.Label(eleve_info, text=f"Date de naissance: {data['eleve']['date_naissance']}", font=("Helvetica", 12), foreground=self.frame.text_color).pack(anchor="w", pady=2)

    def _create_family_details(self, parent, data, column):
        """Crée la section des détails de la famille."""
        famille_info = ttk.Frame(parent, style='TFrame')
        famille_info.grid(row=0, column=column, sticky="w")
        
        ttk.Label(famille_info, text=f"Responsable: {data['famille']['prenom_responsable']} {data['famille']['nom_responsable']}", font=("Helvetica", 14, "bold"), foreground=self.frame.text_color).pack(anchor="w", pady=2)
        ttk.Label(famille_info, text=f"Adresse: {data['famille']['adresse']}", font=("Helvetica", 12), foreground=self.frame.text_color).pack(anchor="w", pady=2)
        ttk.Label(famille_info, text=f"{data['ville']['code_postal']} {data['ville']['nom']}", font=("Helvetica", 12), foreground=self.frame.text_color).pack(anchor="w", pady=2)

    def _create_grades_section(self, parent, data):
        """Crée la section des notes par matière."""
        notes_frame = ttk.Frame(parent, style='TFrame', padding=(10, 20, 10, 10))
        notes_frame.pack(fill="both", expand=True)
        notes_frame.columnconfigure(0, weight=1)
        notes_frame.rowconfigure(0, weight=1)
        
        ttk.Label(notes_frame, text="Résultats par matière", font=("Helvetica", 14, "bold"), foreground=self.frame.text_color).pack(anchor="w", pady=(0, 10))
        
        tree_container = ttk.Frame(notes_frame, style='Content.TFrame', padding=1)
        tree_container.pack(fill="both", expand=True)
        tree_container.columnconfigure(0, weight=1)
        tree_container.rowconfigure(0, weight=1)
        
        self._create_grades_table(tree_container)
        self._populate_grades_table(data)

    def _create_grades_table(self, parent):
        """Crée le tableau pour afficher les notes."""
        self.frame.notes_tree = ttk.Treeview(parent, columns=("matiere", "enseignant", "notes", "moyenne", "coef_total"), show="headings", style="Custom.Treeview")
        
        self.frame.notes_tree.heading("matiere", text="Matière", anchor=tk.W)
        self.frame.notes_tree.heading("enseignant", text="Enseignant", anchor=tk.W)
        self.frame.notes_tree.heading("notes", text="Notes", anchor=tk.W)
        self.frame.notes_tree.heading("moyenne", text="Moyenne", anchor=tk.CENTER)
        self.frame.notes_tree.heading("coef_total", text="Coef Total", anchor=tk.CENTER)

        self.frame.notes_tree.column("matiere", width=180, minwidth=150)
        self.frame.notes_tree.column("enseignant", width=180, minwidth=150)
        self.frame.notes_tree.column("notes", width=250, minwidth=200)
        self.frame.notes_tree.column("moyenne", width=100, minwidth=80, anchor=tk.CENTER)
        self.frame.notes_tree.column("coef_total", width=100, minwidth=80, anchor=tk.CENTER)
        
        self.frame.notes_tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.frame.notes_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.frame.notes_tree.configure(yscrollcommand=scrollbar.set)

    def _populate_grades_table(self, data):
        """Remplit le tableau avec les données des notes."""
        # Vider le tableau avant de le remplir
        for i in self.frame.notes_tree.get_children():
            self.frame.notes_tree.delete(i)
            
        # Appliquer les tags pour les couleurs de lignes alternées
        self.frame.notes_tree.tag_configure("oddrow", background="#F0F4F8")
        self.frame.notes_tree.tag_configure("evenrow", background=self.frame.card_color)

        # Afficher les données pour chaque matière
        for i, matiere_data in enumerate(data['matieres']):
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            
            enseignant_nom = matiere_data.get('enseignant', 'N/A')
            notes_list = matiere_data.get('notes', [])
            notes_str = ", ".join([f"{note['valeur']} (coef {note['coefficient']})" for note in notes_list])
            moyenne_str = f"{matiere_data['moyenne']:.2f}" if matiere_data['moyenne'] is not None else "N/A"
            coef_total_str = str(matiere_data.get('coefficient_total', 0))
            
            self.frame.notes_tree.insert("", "end", values=(
                matiere_data['nom'],
                enseignant_nom,
                notes_str,
                moyenne_str,
                coef_total_str
            ), tags=(tag,))

    def _create_footer_section(self, parent, data):
        """Crée la section de pied de page avec la moyenne générale."""
        footer_frame = ttk.Frame(parent, style='Content.TFrame', padding=15)
        footer_frame.pack(fill="x", padx=10, pady=(20, 10))
        footer_frame.columnconfigure(1, weight=1)
        
        moyenne_generale_str = f"{data['moyenne_generale']:.2f}" if data['moyenne_generale'] is not None else "N/A"
        
        ttk.Label(footer_frame, text="Moyenne Générale:", font=("Helvetica", 14, "bold"), foreground=self.frame.text_color).grid(row=0, column=0, sticky="e", padx=5)
        
        moyenne_color = self.frame.success_color if data['moyenne_generale'] >= 10 else "#E53E3E"
        moyenne_label = ttk.Label(footer_frame, text=moyenne_generale_str, font=("Helvetica", 16, "bold"), foreground=moyenne_color)
        moyenne_label.grid(row=0, column=1, sticky="w", padx=5)
