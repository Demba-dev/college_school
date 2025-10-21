import tkinter as tk
from tkinter import ttk, messagebox
from models.note import Note
from models.eleve import Eleve
from models.matiere import Matiere
from utils.validation import is_positive_float, is_integer # Pour validation de note et coefficient

class AddEditNoteDialog(tk.Toplevel):
    def __init__(self, parent, note_id=None, numero_eleve_prefill=None, numero_matiere_prefill=None):
        super().__init__(parent)
        self.parent = parent
        self.note_id = note_id
        self.note = None
        self.eleves = {} # {display_name: numero_eleve}
        self.matieres = {} # {display_name: numero_matiere}
        self.result = None

        self.title("Ajouter/Modifier une Note")
        self.geometry("450x400")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.lift()
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

        self._create_widgets()
        self._load_dependencies()

        if numero_eleve_prefill:
            eleve_obj = Eleve.get_by_id(numero_eleve_prefill)
            if eleve_obj:
                eleve_display = f"{eleve_obj.prenom_eleve} {eleve_obj.nom_eleve} (ID: {eleve_obj.numero_eleve})"
                self.eleve_combobox.set(eleve_display)
        if numero_matiere_prefill:
            matiere_obj = Matiere.get_by_id(numero_matiere_prefill)
            if matiere_obj:
                # Matiere.get_by_id ne contient pas directement le nom de la classe/enseignant
                # On doit le reconstruire ou utiliser une méthode jointe du modèle Matiere
                from models.classe import Classe
                from models.enseignant import Enseignant
                classe_obj = Classe.get_by_id(matiere_obj.numero_classe)
                enseignant_obj = Enseignant.get_by_id(matiere_obj.numero_enseignant)
                matiere_display = f"{matiere_obj.discipline} ({classe_obj.nom_classe}, {enseignant_obj.nom_enseignant})"
                self.matiere_combobox.set(matiere_display)


        if self.note_id is not None:
            self.title("Modifier une Note")
            self._load_note_data()
        else:
            self.title("Ajouter une Note")

    def _create_widgets(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        labels = ["Élève:", "Matière:", "Note:", "Coefficient:", "Remarques:"]
        self.entries = {}
        row = 0

        for text in labels:
            ttk.Label(main_frame, text=text).grid(row=row, column=0, sticky="w", pady=5, padx=5)
            if text == "Élève:":
                self.eleve_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.eleve_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['eleve'] = self.eleve_combobox
            elif text == "Matière:":
                self.matiere_combobox = ttk.Combobox(main_frame, state="readonly", width=30)
                self.matiere_combobox.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['matiere'] = self.matiere_combobox
            elif text == "Remarques:":
                self.remarques_text = tk.Text(main_frame, height=4, width=30)
                self.remarques_text.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                self.entries['remarques_note'] = self.remarques_text
            else:
                entry = ttk.Entry(main_frame, width=40)
                entry.grid(row=row, column=1, sticky="ew", pady=5, padx=5)
                if text == "Note:": self.entries['note_valeur'] = entry
                elif text == "Coefficient:": self.entries['coefficient'] = entry
            row += 1

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="Enregistrer", command=self._on_save).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Annuler", command=self._on_cancel).pack(side="left", padx=5)

        main_frame.grid_columnconfigure(1, weight=1)

    def _load_dependencies(self):
        # Charger les élèves
        eleves_data = Eleve.get_all()
        eleve_names = []
        for e in eleves_data:
            display_name = f"{e.prenom_eleve} {e.nom_eleve} (ID: {e.numero_eleve})"
            self.eleves[display_name] = e.numero_eleve
            eleve_names.append(display_name)
        self.eleve_combobox['values'] = eleve_names
        if eleve_names:
            self.eleve_combobox.set(eleve_names[0])

        # Charger les matières
        matieres_data = Matiere.get_all_with_details() # Nécessitera une méthode jointe dans Matiere
        matiere_names = []
        for m in matieres_data:
            # Assurez-vous que cette méthode Matiere.get_all_with_details() retourne les noms des classes/enseignants
            display_name = f"{m['discipline']} ({m['nom_classe']}, {m['prenom_enseignant']} {m['nom_enseignant']})"
            self.matieres[display_name] = m['numero_matiere']
            matiere_names.append(display_name)
        self.matiere_combobox['values'] = matiere_names
        if matiere_names:
            self.matiere_combobox.set(matiere_names[0])

    def _load_note_data(self):
        self.note = Note.get_by_id(self.note_id)
        if self.note:
            self.entries['note_valeur'].insert(0, str(self.note.note_valeur))
            self.entries['coefficient'].insert(0, str(self.note.coefficient))
            self.entries['remarques_note'].insert("1.0", self.note.remarques_note)
            
            # Sélectionner l'élève
            eleve_obj = Eleve.get_by_id(self.note.numero_eleve)
            if eleve_obj:
                display_name = f"{eleve_obj.prenom_eleve} {eleve_obj.nom_eleve} (ID: {eleve_obj.numero_eleve})"
                self.eleve_combobox.set(display_name)
            
            # Sélectionner la matière (nécessite une refonte si get_by_id ne suffit pas)
            # Pour l'instant, faisons simple : si Matiere.get_by_id retourne assez d'info pour la display_name
            # Il est plus simple d'utiliser Matiere.get_all_with_details() et de trouver la correspondance
            matiere_details = Matiere.get_all_with_details()
            for md in matiere_details:
                if md['numero_matiere'] == self.note.numero_matiere:
                    display_name = f"{md['discipline']} ({md['nom_classe']}, {md['prenom_enseignant']} {md['nom_enseignant']})"
                    self.matiere_combobox.set(display_name)
                    break
        else:
            messagebox.showerror("Erreur", "Note non trouvée.")
            self.destroy()

    def _on_save(self):
        note_valeur_str = self.entries['note_valeur'].get().strip()
        coefficient_str = self.entries['coefficient'].get().strip()
        remarques_note = self.entries['remarques_note'].get("1.0", tk.END).strip()

        selected_eleve_display = self.eleve_combobox.get()
        numero_eleve = self.eleves.get(selected_eleve_display)
        selected_matiere_display = self.matiere_combobox.get()
        numero_matiere = self.matieres.get(selected_matiere_display)

        if not numero_eleve or not numero_matiere or not note_valeur_str or not coefficient_str:
            messagebox.showerror("Erreur de saisie", "L'élève, la matière, la note et le coefficient sont obligatoires.")
            return

        if not is_positive_float(note_valeur_str):
            messagebox.showerror("Erreur de saisie", "La note doit être un nombre positif.")
            return
        if not is_integer(coefficient_str) or int(coefficient_str) <= 0:
            messagebox.showerror("Erreur de saisie", "Le coefficient doit être un entier positif.")
            return

        note_valeur = float(note_valeur_str)
        coefficient = int(coefficient_str)

        if self.note:
            self.note.numero_eleve = numero_eleve
            self.note.numero_matiere = numero_matiere
            self.note.note_valeur = note_valeur
            self.note.coefficient = coefficient
            self.note.remarques_note = remarques_note if remarques_note else None
            success = self.note.save()
            if success:
                messagebox.showinfo("Succès", "Note mise à jour avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour de la note.")
        else:
            new_note = Note(
                numero_eleve=numero_eleve, numero_matiere=numero_matiere,
                note_valeur=note_valeur, coefficient=coefficient,
                remarques_note=remarques_note if remarques_note else None
            )
            success_id = new_note.save()
            if success_id:
                messagebox.showinfo("Succès", "Note ajoutée avec succès.")
                self.result = True
                self.destroy()
            else:
                messagebox.showerror("Erreur", "Échec de l'ajout de la note.")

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
    from utils.validation import is_positive_float, is_integer # Importez maintenant

    # Fonction factice pour le test si elle n'existe pas encore dans utils.validation
    def is_positive_float(value_str):
        if not value_str: return False
        try:
            value = float(value_str)
            return value >= 0
        except ValueError:
            return False
    
    def is_integer(value_str):
        if not value_str: return False
        try:
            int(value_str)
            return True
        except ValueError:
            return False

    root = tk.Tk()
    root.withdraw()

    print("Test d'ajout de note...")
    dialog = AddEditNoteDialog(root)
    result = dialog.show()
    print(f"Ajout terminé. Résultat: {result}")

    existing_note = Note.get_all()[0] if Note.get_all() else None
    if existing_note:
        print(f"\nTest de modification de note ID {existing_note.numero_note}...")
        dialog_edit = AddEditNoteDialog(root, note_id=existing_note.numero_note)
        result_edit = dialog_edit.show()
        print(f"Modification terminée. Résultat: {result_edit}")
    else:
        print("\nPas de note existante pour tester la modification.")

    root.destroy()