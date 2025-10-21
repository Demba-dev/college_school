import sys
import os

# Ajoute le répertoire parent au chemin de recherche pour les imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db import db_manager

class Note:
    TABLE_NAME = "Note"

    def __init__(self, numero_eleve, numero_matiere, note_valeur, coefficient=1, remarques_note=None, numero_note=None):
        self.numero_note = numero_note # Sera None pour une nouvelle note, rempli pour une existante
        self.numero_eleve = numero_eleve
        self.numero_matiere = numero_matiere
        self.note_valeur = float(note_valeur)  # Conversion explicite en float
        self.coefficient = int(coefficient)    # Conversion explicite en int
        self.remarques_note = remarques_note

    def validate(self):
        """
        Valide les données de la note avant sauvegarde.
        Retourne (True, None) si valide, (False, message_erreur) sinon.
        """
        # Vérifier que la note est dans une plage valide (0-20 par exemple)
        if not (0 <= self.note_valeur <= 20):
            return False, "La note doit être comprise entre 0 et 20."
        
        # Vérifier que le coefficient est positif
        if self.coefficient <= 0:
            return False, "Le coefficient doit être un nombre positif."
            
        return True, None

    def save(self):
        """
        Crée ou met à jour une note dans la base de données.
        Retourne l'ID de la note si réussie, None sinon.
        """
        # Valider les données avant sauvegarde
        is_valid, error_message = self.validate()
        if not is_valid:
            print(f"Erreur de validation: {error_message}")
            return None
            
        try:
            if self.numero_note:
                # Mise à jour d'une note existante
                sql = f"""
                    UPDATE {self.TABLE_NAME}
                    SET numero_eleve = ?, numero_matiere = ?, note_valeur = ?, coefficient = ?, remarques_note = ?
                    WHERE numero_note = ?
                """
                db_manager.execute_query(sql, (self.numero_eleve, self.numero_matiere, self.note_valeur, 
                                              self.coefficient, self.remarques_note, self.numero_note))
                return self.numero_note
            else:
                # Création d'une nouvelle note
                sql = f"""
                    INSERT INTO {self.TABLE_NAME} (numero_eleve, numero_matiere, note_valeur, coefficient, remarques_note)
                    VALUES (?, ?, ?, ?, ?)
                """
                self.numero_note = db_manager.execute_query(sql, (self.numero_eleve, self.numero_matiere, 
                                                                 self.note_valeur, self.coefficient, self.remarques_note))
                return self.numero_note
        except Exception as e:
            print(f"Erreur lors de la sauvegarde de la note: {str(e)}")
            return None

    def delete(self):
        """
        Supprime une note de la base de données.
        Retourne True si la suppression est réussie, False sinon.
        """
        try:
            if self.numero_note:
                sql = f"DELETE FROM {self.TABLE_NAME} WHERE numero_note = ?"
                db_manager.execute_query(sql, (self.numero_note,))
                return True
            return False
        except Exception as e:
            print(f"Erreur lors de la suppression de la note: {str(e)}")
            return False

    @classmethod
    def get_by_id(cls, numero_note):
        """
        Récupère une note par son ID.
        Retourne un objet Note ou None si non trouvé.
        """
        try:
            sql = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_note = ?"
            row = db_manager.fetch_one(sql, (numero_note,))
            return cls(**row) if row else None
        except Exception as e:
            print(f"Erreur lors de la récupération de la note: {str(e)}")
            return None

    @classmethod
    def get_notes_by_eleve(cls, numero_eleve):
        """
        Récupère toutes les notes d'un élève.
        Retourne une liste d'objets Note.
        """
        try:
            sql = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_eleve = ?"
            rows = db_manager.fetch_all(sql, (numero_eleve,))
            return [cls(**row) for row in rows] if rows else []
        except Exception as e:
            print(f"Erreur lors de la récupération des notes de l'élève: {str(e)}")
            return []
    
    @classmethod
    def get_notes_by_matiere(cls, numero_matiere):
        """
        Récupère toutes les notes pour une matière donnée.
        Retourne une liste d'objets Note.
        """
        try:
            sql = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_matiere = ?"
            rows = db_manager.fetch_all(sql, (numero_matiere,))
            return [cls(**row) for row in rows] if rows else []
        except Exception as e:
            print(f"Erreur lors de la récupération des notes de la matière: {str(e)}")
            return []
    
    @classmethod
    def get_notes_by_eleve_and_matiere(cls, numero_eleve, numero_matiere):
        """
        Récupère toutes les notes d'un élève pour une matière spécifique.
        Retourne une liste d'objets Note.
        """
        try:
            sql = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_eleve = ? AND numero_matiere = ?"
            rows = db_manager.fetch_all(sql, (numero_eleve, numero_matiere))
            return [cls(**row) for row in rows] if rows else []
        except Exception as e:
            print(f"Erreur lors de la récupération des notes: {str(e)}")
            return []
    
    @classmethod
    def calculate_average_by_eleve(cls, numero_eleve):
        """
        Calcule la moyenne pondérée des notes d'un élève.
        Retourne (moyenne, somme_coefficients) ou (None, 0) si aucune note.
        """
        try:
            notes = cls.get_notes_by_eleve(numero_eleve)
            if not notes:
                return None, 0
                
            total_points = sum(note.note_valeur * note.coefficient for note in notes)
            total_coefficients = sum(note.coefficient for note in notes)
            
            if total_coefficients == 0:
                return None, 0
                
            return total_points / total_coefficients, total_coefficients
        except Exception as e:
            print(f"Erreur lors du calcul de la moyenne: {str(e)}")
            return None, 0
    
    @classmethod
    def calculate_average_by_eleve_and_matiere(cls, numero_eleve, numero_matiere):
        """
        Calcule la moyenne pondérée des notes d'un élève pour une matière spécifique.
        Retourne (moyenne, somme_coefficients) ou (None, 0) si aucune note.
        """
        try:
            notes = cls.get_notes_by_eleve_and_matiere(numero_eleve, numero_matiere)
            if not notes:
                return None, 0
                
            total_points = sum(note.note_valeur * note.coefficient for note in notes)
            total_coefficients = sum(note.coefficient for note in notes)
            
            if total_coefficients == 0:
                return None, 0
                
            return total_points / total_coefficients, total_coefficients
        except Exception as e:
            print(f"Erreur lors du calcul de la moyenne par matière: {str(e)}")
            return None, 0

    @classmethod
    def get_notes_with_matiere_info(cls, numero_eleve):
        """
        Récupère toutes les notes d'un élève avec les informations de la matière.
        Retourne une liste de dictionnaires contenant les notes et les informations de matière.
        """
        try:
            sql = f"""
                SELECT n.*, m.nom_matiere 
                FROM {cls.TABLE_NAME} n
                JOIN Matiere m ON n.numero_matiere = m.numero_matiere
                WHERE n.numero_eleve = ?
            """
            rows = db_manager.fetch_all(sql, (numero_eleve,))
            return rows if rows else []
        except Exception as e:
            print(f"Erreur lors de la récupération des notes avec infos matière: {str(e)}")
            return []

# --- Bloc de test pour le modèle Note ---
if __name__ == "__main__":
    print("\n**** Début du test du modèle Note ****")

    # Test de validation
    print("\nTest de validation des notes...")
    note_invalide = Note(numero_eleve=1, numero_matiere=2, note_valeur=25.0)  # Note > 20
    is_valid, error = note_invalide.validate()
    print(f"Note de 25.0 est valide ? {is_valid}, Erreur: {error}")

    # Création et sauvegarde d'une nouvelle note pour Lucas (ID 1) en Français (ID 2)
    print("\nCréation et sauvegarde d'une nouvelle note (Lucas, Français, 14.0)...")
    nouvelle_note = Note(numero_eleve=1, numero_matiere=2, note_valeur=14.0, coefficient=1, remarques_note="Progrès constants")
    note_id = nouvelle_note.save()
    if note_id:
        print(f"Nouvelle note créée avec ID : {note_id}")
        nouvelle_note.numero_note = note_id # Mettre à jour l'ID de l'objet pour les opérations futures
    else:
        print("Échec de la création de la note.")
        note_id = None # S'assurer que note_id est None si la création échoue

    if note_id:
        # Récupération de la note par ID
        print(f"\nRécupération de la note avec ID {note_id}:")
        note_recuperee = Note.get_by_id(note_id)
        if note_recuperee:
            print(f"Note trouvée: Eleve={note_recuperee.numero_eleve}, Matiere={note_recuperee.numero_matiere}, Valeur={note_recuperee.note_valeur}")
        else:
            print("Note non trouvée.")

        # Mise à jour de la note
        print("\nMise à jour de la note (passage à 16.5)...")
        nouvelle_note.note_valeur = 16.5
        if nouvelle_note.save():
            print("Note mise à jour avec succès.")
    
            note_mise_a_jour = Note.get_by_id(note_id)
            if note_mise_a_jour:
                print(f"Nouvelle valeur: {note_mise_a_jour.note_valeur}")
            else:
                print("Note non trouvée après mise à jour.")
        else:
            print("Échec de la mise à jour de la note.")

    # Récupération de toutes les notes d'un élève (Lucas, ID 1)
    print("\nRécupération de toutes les notes de Lucas (ID 1):")
    notes_lucas = Note.get_notes_by_eleve(1)
    for note in notes_lucas:
        print(f" - Note ID: {note.numero_note}, Matiere: {note.numero_matiere}, Valeur: {note.note_valeur}")

    # Récupération de toutes les notes d'une matière (Français, ID 2)
    print("\nRécupération de toutes les notes pour le Français (ID 2):")
    notes_francais = Note.get_notes_by_matiere(2)
    for note in notes_francais:
        print(f" - Note ID: {note.numero_note}, Eleve: {note.numero_eleve}, Valeur: {note.note_valeur}")

    # Test de la nouvelle méthode pour récupérer les notes par élève et matière
    print("\nRécupération des notes de Lucas (ID 1) en Français (ID 2):")
    notes_lucas_francais = Note.get_notes_by_eleve_and_matiere(1, 2)
    for note in notes_lucas_francais:
        print(f" - Note ID: {note.numero_note}, Valeur: {note.note_valeur}, Coefficient: {note.coefficient}")

    # Test du calcul de moyenne
    print("\nCalcul de la moyenne de Lucas (ID 1):")
    moyenne, total_coef = Note.calculate_average_by_eleve(1)
    if moyenne is not None:
        print(f"Moyenne générale: {moyenne:.2f} (total coefficients: {total_coef})")
    else:
        print("Aucune note trouvée pour calculer la moyenne.")

    # Test du calcul de moyenne par matière
    print("\nCalcul de la moyenne de Lucas (ID 1) en Français (ID 2):")
    moyenne_matiere, coef_matiere = Note.calculate_average_by_eleve_and_matiere(1, 2)
    if moyenne_matiere is not None:
        print(f"Moyenne en Français: {moyenne_matiere:.2f} (total coefficients: {coef_matiere})")
    else:
        print("Aucune note trouvée pour calculer la moyenne en Français.")

    # Test de récupération des notes avec informations de matière
    print("\nRécupération des notes de Lucas (ID 1) avec informations de matière:")
    notes_avec_matieres = Note.get_notes_with_matiere_info(1)
    for note_info in notes_avec_matieres:
        print(f" - Note: {note_info['note_valeur']}, Matière: {note_info['nom_matiere']}")

    # Suppression de la note si elle a été créée
    if note_id:
        print(f"\nSuppression de la note avec ID {note_id}...")
        if nouvelle_note.delete():
            print(f"Note ID {note_id} supprimée avec succès.")
        else:
            print("Échec de la suppression de la note.")
        
        note_supprimee = Note.get_by_id(note_id)
        print(f"Note toujours présente après suppression ? {note_supprimee is not None}")

    print("\n**** Fin du test du modèle Note ****")
