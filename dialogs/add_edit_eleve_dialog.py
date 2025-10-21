import tkinter as tk
from tkinter import ttk, messagebox
from models.eleve import Eleve
from models.famille import Famille # Pour la liste déroulante des familles
from utils.validation import is_valid_date # Supposons une fonction de validation de date

class AddEditEleveDialog(tk.Toplevel):
    def __init__(self, parent, eleve_id=None, numero_famille_prefill=None):
        super().__init__(parent)
        self.parent = parent
        self.eleve_id = eleve_id
        self.eleve = None
        self.familles = {} # Dictionnaire pour stocker {nom_responsable: numero_famille}
        self.result = None

        self.title("Ajouter/Modifier un Élève")
        self.geometry("450x350")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.lift()
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

        self._create_widgets()
        self._load_familles()

        if numero_famille_prefill:
            # Pré-sélectionne la famille si fournie (utile depuis le dialogue Famille)
            famille_obj = Famille.get_by_id(numero_famille_prefill)
            if famille_obj:
                famille_nom_complet = f"{famille_obj.prenom_responsable} {famille_obj.nom_responsable} (ID: {famille_obj.numero_famille})"
                if famille_nom_complet in self.familles:
                    self.famille_combobox.set(famille_nom_complet)

        if self.eleve_id is not None:
            self.title("Modifier un Élève")
            self._load_eleve_data()
        else:
            self.title("Ajouter un Élève")

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        labels = ["Famille:", "Nom Élève:", "Prénom Élève:", "Date de Naissance (AAAA-MM-JJ):"]
        self.entries = {}
        row = 0

        for text in labels:
            ttk.Label(main_frame, text=text).grid(row=row, column=0, sticky="w", pady=5, padx=5)
            if text == "Famille:":
                self.famille_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.famille_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['famille'] = self.famille_combobox
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                if text == "Nom Élève:": self.entries['nom_eleve'] = entry
                elif text == "Prénom Élève:": self.entries['prenom_eleve'] = entry
                elif text == "Date de Naissance (AAAA-MM-JJ):": self.entries['date_de_naissance'] = entry
            row += 1

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        main_frame.grid_columnconfigure(1, weight=1)

    def _load_familles(self):
        familles_data = Famille.get_all()
        famille_names = []
        for famille in familles_data:
            # Format pour affichage: "Prénom Nom (ID: X)"
            display_name = f"{famille.prenom_responsable} {famille.nom_responsable} (ID: {famille.numero_famille})"
            self.familles[display_name] = famille.numero_famille
            famille_names.append(display_name)
        
        self.famille_combobox['values'] = famille_names
        if famille_names:
            self.famille_combobox.set(famille_names[0])

    def _load_eleve_data(self):
        self.eleve = Eleve.get_by_id(self.eleve_id)
        if self.eleve:
            self.entries['nom_eleve'].insert(0, self.eleve.nom_eleve)
            self.entries['prenom_eleve'].insert(0, self.eleve.prenom_eleve)
            self.entries['date_de_naissance'].insert(0, self.eleve.date_de_naissance)
            
            famille_obj = Famille.get_by_id(self.eleve.numero_famille)
            if famille_obj:
                display_name = f"{famille_obj.prenom_responsable} {famille_obj.nom_responsable} (ID: {famille_obj.numero_famille})"
                self.famille_combobox.set(display_name)
        else:
            messagebox.showerror("Erreur", "Élève non trouvé.")
            self.destroy()

    def _on_save(self):
        nom_eleve = self.entries['nom_eleve'].get().strip()
        prenom_eleve = self.entries['prenom_eleve'].get().strip()
        date_naissance = self.entries['date_de_naissance'].get().strip()
        selected_famille_display = self.famille_combobox.get()
        numero_famille = self.familles.get(selected_famille_display)

        if not nom_eleve or not prenom_eleve or not numero_famille:
            messagebox.showerror("Erreur de saisie", "Le nom, le prénom de l'élève et la famille sont obligatoires.")
            return
        if date_naissance and not is_valid_date(date_naissance):
            messagebox.showerror("Erreur de saisie", "Format de date de naissance invalide (attendu AAAA-MM-JJ).")
            return

        if self.eleve:
            self.eleve.nom_eleve = nom_eleve
            self.eleve.prenom_eleve = prenom_eleve
            self.eleve.date_de_naissance = date_naissance
            self.eleve.numero_famille = numero_famille
            success = self.eleve.save()
            if success:
                messagebox.showinfo("Succès", "Élève mis à jour avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de l'élève.")
        else:
            new_eleve = Eleve(
                nom_eleve=nom_eleve, prenom_eleve=prenom_eleve,
                date_de_naissance=date_naissance, numero_famille=numero_famille
            )
            success_id = new_eleve.save()
            if success_id:
                messagebox.showinfo("Succès", "Élève ajouté avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout de l'élève.")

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

    import sys
    sys.path.append('.')
    from utils.validation import is_valid_date # Importez maintenant

    # Fonction factice pour le test si elle n'existe pas encore dans utils.validation
    def is_valid_date(date_str):
        if not date_str: return True
        try:
            # Tente de convertir en date pour vérifier le format AAAA-MM-JJ
            from datetime import datetime
            datetime.strptime(date_str, '%Y-%m-%d')
            return True
        except ValueError:
            return False

    root = tk.Tk()
    root.withdraw()

    print("Test d'ajout d'élève...")
    dialog = AddEditEleveDialog(root)
    result = dialog.show()
    print(f"Ajout terminé. Résultat: {result}")

    existing_eleve = Eleve.get_all()[0] if Eleve.get_all() else None
    if existing_eleve:
        print(f"\nTest de modification d'élève ID {existing_eleve.numero_eleve}...")
        dialog_edit = AddEditEleveDialog(root, eleve_id=existing_eleve.numero_eleve)
        result_edit = dialog_edit.show()
        print(f"Modification terminée. Résultat: {result_edit}")
    else:
        print("\nPas d'élève existant pour tester la modification.")

    root.destroy()