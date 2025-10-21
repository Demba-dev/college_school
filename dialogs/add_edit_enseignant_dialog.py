import tkinter as tk
from tkinter import ttk, messagebox
from models.enseignant import Enseignant
from models.ville import Ville
from utils.validation import validate_phone_number, is_valid_email

class AddEditEnseignantDialog(tk.Toplevel):
    def __init__(self, parent, enseignant_id=None):
        super().__init__(parent)
        self.parent = parent
        self.enseignant_id = enseignant_id
        self.enseignant = None
        self.villes = {}
        self.result = None

        self.title("Ajouter/Modifier un Enseignant")
        self.geometry("450x400")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.lift()

        self._create_widgets()
        self._load_villes()

        if self.enseignant_id is not None:
            self.title("Modifier un Enseignant")
            self._load_enseignant_data()
        else:
            self.title("Ajouter un Enseignant")

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        labels = ["Prénom Enseignant:", "Nom Enseignant:", "Adresse:", "Ville:", "Téléphone:", "Email:"]
        self.entries = {}
        row = 0

        for text in labels:
            ttk.Label(main_frame, text=text).grid(row=row, column=0, sticky="w", pady=5, padx=5)
            if text == "Ville:":
                self.ville_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.ville_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['ville'] = self.ville_combobox
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                if text == "Prénom Enseignant:": self.entries['prenom_enseignant'] = entry
                elif text == "Nom Enseignant:": self.entries['nom_enseignant'] = entry
                elif text == "Adresse:": self.entries['adresse'] = entry
                elif text == "Téléphone:": self.entries['telephone'] = entry
                elif text == "Email:": self.entries['email'] = entry
            row += 1

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        main_frame.grid_columnconfigure(1, weight=1)

    def _load_villes(self):
        villes_data = Ville.get_all()
        for ville in villes_data:
            self.villes[ville.nom_ville] = ville.code_ville
        
        self.ville_combobox['values'] = list(self.villes.keys())
        if self.ville_combobox['values']:
            self.ville_combobox.set(self.ville_combobox['values'][0])

    def _load_enseignant_data(self):
        self.enseignant = Enseignant.get_by_id(self.enseignant_id)
        if self.enseignant:
            self.entries['prenom_enseignant'].insert(0, self.enseignant.prenom_enseignant)
            self.entries['nom_enseignant'].insert(0, self.enseignant.nom_enseignant)
            self.entries['adresse'].insert(0, self.enseignant.adresse)
            self.entries['telephone'].insert(0, self.enseignant.telephone)
            self.entries['email'].insert(0, self.enseignant.email)
            
            ville_obj = Ville.get_by_id(self.enseignant.code_ville)
            if ville_obj:
                self.ville_combobox.set(ville_obj.nom_ville)
        else:
            messagebox.showerror("Erreur", "Enseignant non trouvé.")
            self.destroy()

    def _on_save(self):
        prenom_enseignant = self.entries['prenom_enseignant'].get().strip()
        nom_enseignant = self.entries['nom_enseignant'].get().strip()
        adresse = self.entries['adresse'].get().strip()
        telephone = self.entries['telephone'].get().strip()
        email = self.entries['email'].get().strip()
        selected_ville_nom = self.ville_combobox.get()
        code_ville = self.villes.get(selected_ville_nom)

        if not prenom_enseignant or not nom_enseignant or not code_ville:
            messagebox.showerror("Erreur de saisie", "Le prénom, le nom de l'enseignant et la ville sont obligatoires.")
            return

        if telephone and not validate_phone_number(telephone):
            messagebox.showerror("Erreur de saisie", "Numéro de téléphone invalide.")
            return
        
        if email and not is_valid_email(email):
            messagebox.showerror("Erreur de saisie", "Adresse email invalide.")
            return

        if self.enseignant:
            self.enseignant.prenom_enseignant = prenom_enseignant
            self.enseignant.nom_enseignant = nom_enseignant
            self.enseignant.adresse = adresse
            self.enseignant.code_ville = code_ville
            self.enseignant.telephone = telephone
            self.enseignant.email = email
            success = self.enseignant.save()
            if success:
                messagebox.showinfo("Succès", "Enseignant mis à jour avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de l'enseignant.")
        else:
            new_enseignant = Enseignant(
                prenom_enseignant=prenom_enseignant,
                nom_enseignant=nom_enseignant,
                adresse=adresse,
                code_ville=code_ville,
                telephone=telephone,
                email=email
            )
            success_id = new_enseignant.save()
            if success_id:
                messagebox.showinfo("Succès", "Enseignant ajouté avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout de l'enseignant.")

    def _on_cancel(self):
        self.result = False
        self.destroy()

    def show(self):
        self.parent.wait_window(self)
        return self.result

if __name__ == "__main__":
    from db import create_db
    create_db.create_tables()
    create_db.add_sample_data()
    
    # Importation locale de la validation pour le test
    import sys
    sys.path.append('.') # Assurez-vous que le répertoire du projet est dans PYTHONPATH
    from utils.validation import validate_phone_number, is_valid_email

    root = tk.Tk()
    root.withdraw()

    print("Test d'ajout d'enseignant...")
    dialog = AddEditEnseignantDialog(root)
    result = dialog.show()
    print(f"Ajout terminé. Résultat: {result}")

    existing_enseignant = Enseignant.get_all()[0] if Enseignant.get_all() else None
    if existing_enseignant:
        print(f"\nTest de modification d'enseignant ID {existing_enseignant.numero_enseignant}...")
        dialog_edit = AddEditEnseignantDialog(root, enseignant_id=existing_enseignant.numero_enseignant)
        result_edit = dialog_edit.show()
        print(f"Modification terminée. Résultat: {result_edit}")
    else:
        print("\nPas d'enseignant existant pour tester la modification.")

    root.destroy()