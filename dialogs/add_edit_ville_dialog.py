import tkinter as tk
from tkinter import ttk, messagebox

# Importez le modèle Ville et le gestionnaire de DB
from models.ville import Ville
from db import db_manager # Pas directement utilisé ici, mais bon d'avoir la référence

class AddEditVilleDialog(tk.Toplevel):
    def __init__(self, parent, ville_id=None, refresh_callback=None):
        super().__init__(parent)
        self.parent = parent
        self.ville_id = ville_id
        self.refresh_callback = refresh_callback # Callback pour rafraîchir la liste après save
        self.ville_data = None # Pour stocker les données de la ville en mode édition

        self.title("Ajouter/Modifier une Ville")
        self.geometry("400x200")
        self.resizable(False, False)
        self.transient(parent) # Rend le dialogue dépendant de la fenêtre parente
        self.grab_set() # Bloque l'interaction avec la fenêtre parente
        self.protocol("WM_DELETE_WINDOW", self._on_cancel) # Gère la fermeture par la croix

        self._setup_ui()

        if self.ville_id:
            self.title("Modifier une Ville")
            self._load_ville_data()
        else:
            self.title("Ajouter une Ville")

    def _setup_ui(self):
        # Frame principale pour le padding
        main_frame = ttk.Frame(self, padding="15")
        main_frame.pack(fill="both", expand=True)

        # Labels et Entry pour le nom de la ville
        ttk.Label(main_frame, text="Nom de la Ville:").grid(row=0, column=0, sticky="w", pady=5, padx=5)
        self.nom_ville_entry = ttk.Entry(main_frame, width=30)
        self.nom_ville_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=5)

        # Labels et Entry pour le code postal
        ttk.Label(main_frame, text="Code Postal:").grid(row=1, column=0, sticky="w", pady=5, padx=5)
        self.code_postal_entry = ttk.Entry(main_frame, width=30)
        self.code_postal_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=5)

        # Boutons Enregistrer et Annuler
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        # Configuration de la grille pour un étirement correct
        main_frame.grid_columnconfigure(1, weight=1)

    def _load_ville_data(self):
        """Charge les données de la ville si en mode édition."""
        self.ville_data = Ville.get_by_id(self.ville_id)
        if self.ville_data:
            self.nom_ville_entry.insert(0, self.ville_data.nom_ville)
            self.code_postal_entry.insert(0, self.ville_data.code_postal)
        else:
            messagebox.showerror("Erreur", "Ville non trouvée.")
            self.destroy()

    def _on_save(self):
        """Gère l'enregistrement des données de la ville."""
        nom_ville = self.nom_ville_entry.get().strip()
        code_postal = self.code_postal_entry.get().strip()

        if not nom_ville or not code_postal:
            messagebox.showwarning("Attention", "Tous les champs sont obligatoires.")
            return

        # Simple validation numérique pour le code postal (peut être améliorée)
        if not code_postal.isdigit():
            messagebox.showwarning("Attention", "Le code postal doit être numérique.")
            return

        try:
            if self.ville_id: # Mode modification
                ville = Ville(code_ville=self.ville_id, nom_ville=nom_ville, code_postal=code_postal)
                if ville.update():
                    messagebox.showinfo("Succès", "Ville modifiée avec succès.")
                else:
                    messagebox.showerror("Erreur", "Une ville avec ce nom ou ce code postal existe déjà.")

            else: # Mode ajout
                ville = Ville(nom_ville=nom_ville, code_postal=code_postal)
                if ville.save():
                    messagebox.showinfo("Succès", "Ville ajoutée avec succès.")
                else:
                    messagebox.showerror("Erreur", "Une ville avec ce nom ou ce code postal existe déjà.")

            if self.refresh_callback:
                self.refresh_callback() # Appelle la fonction de rafraîchissement de la frame parente
            self.destroy() # Ferme le dialogue
            self.parent.grab_release() # Relâche le focus sur la fenêtre parente

        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue lors de l'enregistrement: {e}")

    def _on_cancel(self):
        """Gère l'annulation et la fermeture du dialogue."""
        self.destroy()
        self.parent.grab_release() # Relâche le focus sur la fenêtre parente