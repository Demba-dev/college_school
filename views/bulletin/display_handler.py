import tkinter as tk
from tkinter import ttk, messagebox
from models.bulletin_note import BulletinNote

class BulletinDisplayHandler:
    def __init__(self, frame):
        self.frame = frame

    def display_bulletin(self, eleve_id):
        """Affiche le bulletin de l'élève sélectionné avec un design moderne"""
        for widget in self.frame.bulletin_frame.winfo_children():
            widget.destroy()
            
        try:
            bulletin = BulletinNote(eleve_id)
            data = bulletin.get_bulletin_data()
            
            if not data:
                self._display_no_data_message()
                return
                
            # Container principal avec scrollbar
            container = self._create_scrollable_container()
            self._create_student_info_section(container, data)
            self._create_grades_section(container, data)
            self._create_summary_section(container, data)
            
        except ValueError as ve:
            messagebox.showerror("Erreur", str(ve))
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la préparation du bulletin: {str(e)}")

    def _create_scrollable_container(self):
        """Crée un conteneur avec barre de défilement"""
        # Cadre principal avec scrollbar
        main_frame = ttk.Frame(self.frame.bulletin_frame, style='BulletinCard.TFrame')
        main_frame.pack(fill="both", expand=True)
        
        # Canvas et scrollbar - ICI on utilise bg car c'est un widget tk, pas ttk
        canvas = tk.Canvas(main_frame, bg=self.frame.card_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='BulletinCard.TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        return scrollable_frame

    def _create_student_info_section(self, parent, data):
        """Crée la section d'informations élève moderne"""
        header_frame = ttk.Frame(parent, style='BulletinCard.TFrame', padding=25)
        header_frame.pack(fill="x", padx=20, pady=20)
        
        # Grid pour organiser les informations
        header_frame.columnconfigure(0, weight=1)
        header_frame.columnconfigure(1, weight=1)
        
        # Informations élève
        student_section = ttk.Frame(header_frame, style='BulletinCard.TFrame')
        student_section.grid(row=0, column=0, sticky="w", padx=(0, 20))
        
        ttk.Label(student_section, 
                 text="🎓 Informations de l'Élève",
                 font=('Segoe UI', 16, 'bold'),
                 foreground=self.frame.text_color,
                 background=self.frame.card_color).pack(anchor="w", pady=(0, 15))
        
        info_grid = ttk.Frame(student_section, style='BulletinCard.TFrame')
        info_grid.pack(fill="x")
        
        infos = [
            ("👤", f"{data['eleve']['prenom']} {data['eleve']['nom']}"),
            ("🏫", f"Classe: {data['classe']['nom']}"),
            ("📅", f"Année: {data['classe']['annee_scolaire']}"),
            ("🎂", f"Naissance: {data['eleve']['date_naissance']}")
        ]
        
        for icon, text in infos:
            row_frame = ttk.Frame(info_grid, style='BulletinCard.TFrame')
            row_frame.pack(fill="x", pady=3)
            ttk.Label(row_frame, text=icon, font=('Segoe UI', 12), 
                     background=self.frame.card_color).pack(side="left", padx=(0, 8))
            ttk.Label(row_frame, text=text, font=('Segoe UI', 11),
                     foreground=self.frame.secondary_color,
                     background=self.frame.card_color).pack(side="left")
        
        # Informations famille
        family_section = ttk.Frame(header_frame, style='BulletinCard.TFrame')
        family_section.grid(row=0, column=1, sticky="w")
        
        ttk.Label(family_section, 
                 text="Responsable Légal",
                 font=('Segoe UI', 16, 'bold'),
                 foreground=self.frame.text_color,
                 background=self.frame.card_color).pack(anchor="w", pady=(0, 15))
        
        family_grid = ttk.Frame(family_section, style='BulletinCard.TFrame')
        family_grid.pack(fill="x")
        
        family_infos = [
            ("👤", f"{data['famille']['prenom_responsable']} {data['famille']['nom_responsable']}"),
            ("🏠", f"{data['famille']['adresse']}"),
            ("📍", f"{data['ville']['code_postal']} {data['ville']['nom']}")
        ]
        
        for icon, text in family_infos:
            row_frame = ttk.Frame(family_grid, style='BulletinCard.TFrame')
            row_frame.pack(fill="x", pady=3)
            ttk.Label(row_frame, text=icon, font=('Segoe UI', 12), 
                     background=self.frame.card_color).pack(side="left", padx=(0, 8))
            ttk.Label(row_frame, text=text, font=('Segoe UI', 11),
                     foreground=self.frame.secondary_color,
                     background=self.frame.card_color).pack(side="left")

    def _create_grades_section(self, parent, data):
        """Crée la section des notes avec design moderne"""
        grades_container = ttk.Frame(parent, style='BulletinCard.TFrame', padding=20)
        grades_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        ttk.Label(grades_container, 
                 text="📊 Résultats par Matière",
                 font=('Segoe UI', 18, 'bold'),
                 foreground=self.frame.text_color,
                 background=self.frame.card_color).pack(anchor="w", pady=(0, 20))
        
        # Création du tableau moderne
        self._create_modern_grades_table(grades_container, data)

    def _create_modern_grades_table(self, parent, data):
        """Crée un tableau de notes moderne"""
        # Container du tableau
        table_container = ttk.Frame(parent, style='BulletinCard.TFrame')
        table_container.pack(fill="both", expand=True)
        table_container.columnconfigure(0, weight=1)
        table_container.rowconfigure(0, weight=1)
        
        # Style du tableau
        style = ttk.Style()
        style.configure("Modern.Treeview",
                       background="#ffffff",
                       fieldbackground="#ffffff",
                       foreground="#334155",
                       rowheight=35,
                       borderwidth=0,
                       font=('Segoe UI', 10))
        style.configure("Modern.Treeview.Heading",
                       font=('Segoe UI', 11, 'bold'),
                       background="#334155",
                       foreground="#ffffff",
                       relief='flat')
        
        # Création du Treeview
        self.frame.notes_tree = ttk.Treeview(table_container, 
                                           columns=("matiere", "enseignant", "notes", "moyenne", "coef"), 
                                           show="headings",
                                           style="Modern.Treeview",
                                           height=12)
        
        # Configuration des colonnes
        columns_config = [
            ("matiere", "Matière", 200),
            ("enseignant", "Enseignant", 180),
            ("notes", "Notes", 250),
            ("moyenne", "Moyenne", 100),
            ("coef", "Coefficient", 100)
        ]
        
        for col_id, heading, width in columns_config:
            self.frame.notes_tree.heading(col_id, text=heading, anchor=tk.W)
            self.frame.notes_tree.column(col_id, width=width, minwidth=width-20)
        
        self.frame.notes_tree.column("moyenne", anchor=tk.CENTER)
        self.frame.notes_tree.column("coef", anchor=tk.CENTER)
        
        self.frame.notes_tree.grid(row=0, column=0, sticky="nsew")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.frame.notes_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.frame.notes_tree.configure(yscrollcommand=scrollbar.set)
        
        # Remplissage des données
        self._populate_modern_grades_table(data)

    def _populate_modern_grades_table(self, data):
        """Remplit le tableau avec les données"""
        for i in self.frame.notes_tree.get_children():
            self.frame.notes_tree.delete(i)
            
        # Configuration des tags pour les lignes alternées
        self.frame.notes_tree.tag_configure("even", background="#f8fafc")
        self.frame.notes_tree.tag_configure("odd", background="#ffffff")
        
        for i, matiere_data in enumerate(data['matieres']):
            tag = "even" if i % 2 == 0 else "odd"
            
            enseignant_nom = matiere_data.get('enseignant', 'Non assigné')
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

    def _create_summary_section(self, parent, data):
        """Crée la section de résumé moderne"""
        footer_frame = ttk.Frame(parent, style='BulletinCard.TFrame', padding=25)
        footer_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Grid pour les statistiques
        stats_frame = ttk.Frame(footer_frame, style='BulletinCard.TFrame')
        stats_frame.pack(fill="x")
        
        # Moyenne générale
        moyenne_generale = data['moyenne_generale'] if data['moyenne_generale'] is not None else 0
        moyenne_color = self.frame.success_color if moyenne_generale >= 10 else self.frame.error_color
        moyenne_emoji = "✅" if moyenne_generale >= 10 else "⚠️"
        
        moyenne_container = ttk.Frame(stats_frame, style='BulletinCard.TFrame')
        moyenne_container.pack(side="left", padx=(0, 30))
        
        ttk.Label(moyenne_container, 
                 text=f"{moyenne_emoji} Moyenne Générale",
                 font=('Segoe UI', 14, 'bold'),
                 foreground=self.frame.text_color,
                 background=self.frame.card_color).pack(anchor="w")
        
        ttk.Label(moyenne_container, 
                 text=f"{moyenne_generale:.2f}/20",
                 font=('Segoe UI', 24, 'bold'),
                 foreground=moyenne_color,
                 background=self.frame.card_color).pack(anchor="w", pady=(5, 0))
        
        # Appréciation
        appreciation = "Félicitations" if moyenne_generale >= 18 else "Très bien" if moyenne_generale >= 16 else "Bien" if moyenne_generale >= 14 else "Assez bien" if moyenne_generale >= 12 else "Passable" if moyenne_generale >= 10 else "Doit faire des efforts"
        
        appreciation_container = ttk.Frame(stats_frame, style='BulletinCard.TFrame')
        appreciation_container.pack(side="left", padx=(0, 30))
        
        ttk.Label(appreciation_container, 
                 text="📝 Appréciation",
                 font=('Segoe UI', 14, 'bold'),
                 foreground=self.frame.text_color,
                 background=self.frame.card_color).pack(anchor="w")
        
        ttk.Label(appreciation_container, 
                 text=appreciation,
                 font=('Segoe UI', 16),
                 foreground=self.frame.secondary_color,
                 background=self.frame.card_color).pack(anchor="w", pady=(5, 0))

    def _display_no_data_message(self):
        """Affiche un message moderne quand aucune donnée n'est disponible"""
        container = ttk.Frame(self.frame.bulletin_frame, style='BulletinCard.TFrame', padding=60)
        container.pack(fill="both", expand=True)
        
        ttk.Label(container, 
                 text="📭",
                 font=('Segoe UI', 48),
                 foreground=self.frame.secondary_color,
                 background=self.frame.card_color).pack(pady=(0, 20))
        
        ttk.Label(container, 
                 text="Aucune donnée de bulletin disponible",
                 font=('Segoe UI', 16, 'bold'),
                 foreground=self.frame.text_color,
                 background=self.frame.card_color).pack(pady=(0, 10))
        
        ttk.Label(container, 
                 text="Les données de notes ou d'inscription sont manquantes pour cet élève",
                 font=('Segoe UI', 12),
                 foreground=self.frame.secondary_color,
                 background=self.frame.card_color).pack()