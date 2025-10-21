import tkinter as tk
from tkinter import ttk, messagebox
from models.famille import Famille
from models.ville import Ville # Pour la liste déroulante des villes
from utils.validation import validate_phone_number # Supposons que vous ayez une fonction de validation

class AddEditFamilleDialog(tk.Toplevel):
    def __init__(self, parent, famille_id=None):
        super().__init__(parent)
        self.parent = parent
        self.famille_id = famille_id
        self.famille = None
        self.villes = {} # Dictionnaire pour stocker {nom_ville: code_ville}
        self.result = None # Pour stocker si l'opération a réussi

        self.title("Ajouter/Modifier une Famille")
        self.geometry("450x350")
        self.resizable(False, False)
        self.transient(parent) # Rend le dialogue modal par rapport à la fenêtre parente
        self.grab_set()      # Capture tous les événements d'entrée pour ce dialogue
        self.lift()          # Met le dialogue au-dessus des autres fenêtres

        self._create_widgets()
        self._load_villes()

        if self.famille_id is not None:
            self.title("Modifier une Famille")
            self._load_famille_data()
        else:
            self.title("Ajouter une Famille")

        # Protocole pour gérer la fermeture de la fenêtre
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Labels et champs de saisie
        labels = ["Prénom Responsable:", "Nom Responsable:", "Adresse:", "Ville:", "Téléphone:"]
        self.entries = {}
        row = 0

        for text in labels:
            ttk.Label(main_frame, text=text).grid(row=row, column=0, sticky="w", pady=5, padx=5)
            if text == "Ville:":
                self.ville_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.ville_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['ville'] = self.ville_combobox # Utiliser combobox comme entry pour la ville
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                # Stocker les Entry widgets par un identifiant logique
                if text == "Prénom Responsable:": self.entries['prenom_responsable'] = entry
                elif text == "Nom Responsable:": self.entries['nom_responsable'] = entry
                elif text == "Adresse:": self.entries['adresse'] = entry
                elif text == "Téléphone:": self.entries['telephone'] = entry
            row += 1

        # Boutons de sauvegarde et d'annulation
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        # Configuration de la grille pour un meilleur redimensionnement (optionnel mais recommandé)
        main_frame.grid_columnconfigure(1, weight=1)

    def _load_villes(self):
        """Charge les villes depuis la base de données pour la liste déroulante."""
        villes_data = Ville.get_all()
        # Construire un dictionnaire {nom_ville: code_ville}
        for ville in villes_data:
            self.villes[ville.nom_ville] = ville.code_ville
        
        # Mettre à jour les options du combobox
        self.ville_combobox['values'] = list(self.villes.keys())
        if self.ville_combobox['values']:
            self.ville_combobox.set(self.ville_combobox['values'][0]) # Sélectionne la première ville par défaut

    def _load_famille_data(self):
        """Charge les données de la famille si en mode édition."""
        self.famille = Famille.get_by_id(self.famille_id)
        if self.famille:
            self.entries['prenom_responsable'].insert(0, self.famille.prenom_responsable)
            self.entries['nom_responsable'].insert(0, self.famille.nom_responsable)
            self.entries['adresse'].insert(0, self.famille.adresse)
            self.entries['telephone'].insert(0, self.famille.telephone)
            
            # Sélectionner la ville correspondante dans le combobox
            # Il faut d'abord trouver le nom de la ville à partir du code_ville
            ville_obj = Ville.get_by_id(self.famille.code_ville)
            if ville_obj:
                self.ville_combobox.set(ville_obj.nom_ville)
        else:
            messagebox.showerror("Erreur", "Famille non trouvée.")
            self.destroy() # Ferme le dialogue si la famille n'existe pas

    def _on_save(self):
        """Gère l'action de sauvegarde de la famille."""
        prenom_responsable = self.entries['prenom_responsable'].get().strip()
        nom_responsable = self.entries['nom_responsable'].get().strip()
        adresse = self.entries['adresse'].get().strip()
        telephone = self.entries['telephone'].get().strip()
        selected_ville_nom = self.ville_combobox.get()
        code_ville = self.villes.get(selected_ville_nom) # Récupère le code_ville

        # Validation basique
        if not prenom_responsable or not nom_responsable or not code_ville:
            messagebox.showerror("Erreur de saisie", "Le prénom, le nom du responsable et la ville sont obligatoires.")
            return

        if telephone and not validate_phone_number(telephone): # Utilise votre fonction de validation
            messagebox.showerror("Erreur de saisie", "Numéro de téléphone invalide.")
            return

        if self.famille:
            # Mode modification
            self.famille.prenom_responsable = prenom_responsable
            self.famille.nom_responsable = nom_responsable
            self.famille.adresse = adresse
            self.famille.code_ville = code_ville
            self.famille.telephone = telephone
            success = self.famille.save()
            if success:
                messagebox.showinfo("Succès", "Famille mise à jour avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de la famille.")
        else:
            # Mode ajout
            new_famille = Famille(
                prenom_responsable=prenom_responsable,
                nom_responsable=nom_responsable,
                adresse=adresse,
                code_ville=code_ville,
                telephone=telephone
            )
            success_id = new_famille.save()
            if success_id:
                messagebox.showinfo("Succès", "Famille ajoutée avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout de la famille.")

    def _on_cancel(self):
        """Gère l'action d'annulation."""
        self.result = False
        self.destroy()

    # Fonction pour bloquer le reste de l'application pendant que le dialogue est ouvert
    def show(self):
        self.parent.wait_window(self)
        return self.result

# --- Test du dialogue (pour vérifier son fonctionnement autonome) ---
if __name__ == "__main__":
    from db import create_db # Assurez-vous que la DB et les données d'exemple existent
    create_db.create_tables()
    create_db.add_sample_data()

    # Création d'une fonction de validation de téléphone factice pour le test
    # Dans un vrai scénario, 'utils.validation.py' contiendrait cette fonction
    def validate_phone_number(phone_number):
        return len(phone_number) >= 10 and phone_number.isdigit()

    root = tk.Tk()
    root.withdraw() # Cache la fenêtre principale tk par défaut

    # Test d'ajout
    print("Test d'ajout de famille...")
    dialog = AddEditFamilleDialog(root)
    result = dialog.show()
    print(f"Ajout terminé. Résultat: {result}")

    # Test de modification (on récupère une famille existante)
    existing_famille = Famille.get_all_with_ville_nom()
    if existing_famille:
        print(f"\nTest de modification de famille ID {existing_famille[0]['numero_famille']}...")
        dialog_edit = AddEditFamilleDialog(root, famille_id=existing_famille[0]['numero_famille'])
        result_edit = dialog_edit.show()
        print(f"Modification terminée. Résultat: {result_edit}")
    else:
        print("\nPas de famille existante pour tester la modification.")

    root.destroy()