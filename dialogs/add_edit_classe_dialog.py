import tkinter as tk
from tkinter import ttk, messagebox
from models.classe import Classe
from utils.validation import is_integer # Pour l'année scolaire si numérique

class AddEditClasseDialog(tk.Toplevel):
    def __init__(self, parent, classe_id=None):
        super().__init__(parent)
        self.parent = parent
        self.classe_id = classe_id
        self.classe = None
        self.result = None

        self.title("Ajouter/Modifier une Classe")
        self.geometry("450x300")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.lift()

        self._create_widgets()

        if self.classe_id is not None:
            self.title("Modifier une Classe")
            self._load_classe_data()
        else:
            self.title("Ajouter une Classe")

        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        labels = ["Nom Classe:", "Année Scolaire (ex: 2023-2024):", "Remarques:"]
        self.entries = {}
        row = 0

        for text in labels:
            ttk.Label(main_frame, text=text).grid(row=row, column=0, sticky="w", pady=5, padx=5)
            if text == "Remarques:":
                self.remarques_text = tk.Text(main_frame, width=35, height=5)
                self.remarques_text.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['remarques_classe'] = self.remarques_text
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                if text == "Nom Classe:": self.entries['nom_classe'] = entry
                elif text == "Année Scolaire (ex: 2023-2024):": self.entries['annee_scolaire'] = entry
            row += 1

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        main_frame.grid_columnconfigure(1, weight=1)

    def _load_classe_data(self):
        self.classe = Classe.get_by_id(self.classe_id)
        if self.classe:
            self.entries['nom_classe'].insert(0, self.classe.nom_classe)
            self.entries['annee_scolaire'].insert(0, self.classe.annee_scolaire)
            self.entries['remarques_classe'].insert("1.0", self.classe.remarques_classe or "")
        else:
            messagebox.showerror("Erreur", "Classe non trouvée.")
            self.destroy()

    def _on_save(self):
        nom_classe = self.entries['nom_classe'].get().strip()
        annee_scolaire = self.entries['annee_scolaire'].get().strip()
        remarques_classe = self.entries['remarques_classe'].get("1.0", tk.END).strip()

        if not nom_classe or not annee_scolaire:
            messagebox.showerror("Erreur de saisie", "Le nom de la classe et l'année scolaire sont obligatoires.")
            return
        
        # Validation du format AAAA-AAAA pour l'année scolaire
        if not (len(annee_scolaire) == 9 and annee_scolaire[4] == '-' and 
                annee_scolaire[:4].isdigit() and annee_scolaire[5:].isdigit()):
            messagebox.showerror("Erreur de saisie", "Le format de l'année scolaire doit être AAAA-AAAA (ex: 2023-2024).")
            return

        if self.classe:
            self.classe.nom_classe = nom_classe
            self.classe.annee_scolaire = annee_scolaire
            self.classe.remarques_classe = remarques_classe
            success = self.classe.save()
            if success:
                messagebox.showinfo("Succès", "Classe mise à jour avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de la classe.")
        else:
            new_classe = Classe(
                nom_classe=nom_classe,
                annee_scolaire=annee_scolaire,
                remarques_classe=remarques_classe
            )
            success_id = new_classe.save()
            if success_id:
                messagebox.showinfo("Succès", "Classe ajoutée avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout de la classe.")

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
    from utils.validation import is_integer # Assurez-vous d'avoir cette fonction si utilisée

    root = tk.Tk()
    root.withdraw()

    print("Test d'ajout de classe...")
    dialog = AddEditClasseDialog(root)
    result = dialog.show()
    print(f"Ajout terminé. Résultat: {result}")

    existing_classe = Classe.get_all()[0] if Classe.get_all() else None
    if existing_classe:
        print(f"\nTest de modification de classe ID {existing_classe.numero_classe}...")
        dialog_edit = AddEditClasseDialog(root, classe_id=existing_classe.numero_classe)
        result_edit = dialog_edit.show()
        print(f"Modification terminée. Résultat: {result_edit}")
    else:
        print("\nPas de classe existante pour tester la modification.")

    root.destroy()