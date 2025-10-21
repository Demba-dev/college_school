import tkinter as tk
from tkinter import ttk, messagebox
from models.matiere import Matiere
from models.classe import Classe
from models.enseignant import Enseignant

class AddEditMatiereDialog(tk.Toplevel):
    def __init__(self, parent, matiere_id=None):
        super().__init__(parent)
        self.parent = parent
        self.matiere_id = matiere_id
        self.matiere = None
        self.classes = {}
        self.enseignants = {}
        self.result = None

        self.title("Ajouter/Modifier une Matière")
        self.geometry("450x350")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.lift()
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

        self._create_widgets()
        self._load_dependencies()

        if self.matiere_id is not None:
            self.title("Modifier une Matière")
            self._load_matiere_data()
        else:
            self.title("Ajouter une Matière")

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        labels = ["Discipline:", "Classe:", "Enseignant:"]
        self.entries = {}
        row = 0

        for text in labels:
            ttk.Label(main_frame, text=text).grid(row=row, column=0, sticky="w", pady=5, padx=5)
            if text == "Classe:":
                self.classe_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.classe_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['classe'] = self.classe_combobox
            elif text == "Enseignant:":
                self.enseignant_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.enseignant_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['enseignant'] = self.enseignant_combobox
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                if text == "Discipline:": self.entries['discipline'] = entry
            row += 1

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        main_frame.grid_columnconfigure(1, weight=1)

    def _load_dependencies(self):
        # Charger les classes
        classes_data = Classe.get_all()
        class_names = []
        for c in classes_data:
            display_name = f"{c.nom_classe} ({c.annee_scolaire})"
            self.classes[display_name] = c.numero_classe
            class_names.append(display_name)
        self.classe_combobox['values'] = class_names
        if class_names:
            self.classe_combobox.set(class_names[0])

        # Charger les enseignants
        enseignants_data = Enseignant.get_all()
        enseignant_names = []
        for e in enseignants_data:
            display_name = f"{e.prenom_enseignant} {e.nom_enseignant} (ID: {e.numero_enseignant})"
            self.enseignants[display_name] = e.numero_enseignant
            enseignant_names.append(display_name)
        self.enseignant_combobox['values'] = enseignant_names
        if enseignant_names:
            self.enseignant_combobox.set(enseignant_names[0])

    def _load_matiere_data(self):
        self.matiere = Matiere.get_by_id(self.matiere_id)
        if self.matiere:
            self.entries['discipline'].insert(0, self.matiere.discipline)
            
            # Sélectionner la classe
            classe_obj = Classe.get_by_id(self.matiere.numero_classe)
            if classe_obj:
                display_name = f"{classe_obj.nom_classe} ({classe_obj.annee_scolaire})"
                self.classe_combobox.set(display_name)
            
            # Sélectionner l'enseignant
            enseignant_obj = Enseignant.get_by_id(self.matiere.numero_enseignant)
            if enseignant_obj:
                display_name = f"{enseignant_obj.prenom_enseignant} {enseignant_obj.nom_enseignant} (ID: {enseignant_obj.numero_enseignant})"
                self.enseignant_combobox.set(display_name)
        else:
            messagebox.showerror("Erreur", "Matière non trouvée.")
            self.destroy()

    def _on_save(self):
        discipline = self.entries['discipline'].get().strip()
        selected_classe_display = self.classe_combobox.get()
        numero_classe = self.classes.get(selected_classe_display)
        selected_enseignant_display = self.enseignant_combobox.get()
        numero_enseignant = self.enseignants.get(selected_enseignant_display)

        if not discipline or not numero_classe or not numero_enseignant:
            messagebox.showerror("Erreur de saisie", "La discipline, la classe et l'enseignant sont obligatoires.")
            return

        if self.matiere:
            self.matiere.discipline = discipline
            self.matiere.numero_classe = numero_classe
            self.matiere.numero_enseignant = numero_enseignant
            success = self.matiere.save()
            if success:
                messagebox.showinfo("Succès", "Matière mise à jour avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de la matière.")
        else:
            new_matiere = Matiere(
                discipline=discipline, numero_classe=numero_classe,
                numero_enseignant=numero_enseignant
            )
            success_id = new_matiere.save()
            if success_id:
                messagebox.showinfo("Succès", "Matière ajoutée avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout de la matière.")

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

    root = tk.Tk()
    root.withdraw()

    print("Test d'ajout de matière...")
    dialog = AddEditMatiereDialog(root)
    result = dialog.show()
    print(f"Ajout terminé. Résultat: {result}")

    existing_matiere = Matiere.get_all()[0] if Matiere.get_all() else None
    if existing_matiere:
        print(f"\nTest de modification de matière ID {existing_matiere.numero_matiere}...")
        dialog_edit = AddEditMatiereDialog(root, matiere_id=existing_matiere.numero_matiere)
        result_edit = dialog_edit.show()
        print(f"Modification terminée. Résultat: {result_edit}")
    else:
        print("\nPas de matière existante pour tester la modification.")

    root.destroy()