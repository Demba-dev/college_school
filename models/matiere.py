from db.db_manager import execute_query, fetch_all, fetch_one

class Matiere:
    TABLE_NAME = "Matiere"

    def __init__(self, numero_classe, numero_enseignant, discipline, numero_matiere=None):
        self.numero_matiere = numero_matiere
        self.numero_classe = numero_classe
        self.numero_enseignant = numero_enseignant
        self.discipline = discipline

    def save(self):
        """
        Sauvegarde une nouvelle matière ou met à jour une matière existante dans la base de données.
        """
        if self.numero_matiere is None:
            # Nouvelle matière
            query = f"""
                INSERT INTO {self.TABLE_NAME} (numero_classe, numero_enseignant, discipline)
                VALUES (?, ?, ?)
            """
            params = (self.numero_classe, self.numero_enseignant, self.discipline)
            self.numero_matiere = execute_query(query, params)
            print(f"Nouvelle matière créée : {self.discipline} (ID: {self.numero_matiere})")
        else:
            # Mise à jour d'une matière existante
            query = f"""
                UPDATE {self.TABLE_NAME}
                SET numero_classe = ?, numero_enseignant = ?, discipline = ?
                WHERE numero_matiere = ?
            """
            params = (self.numero_classe, self.numero_enseignant, self.discipline, self.numero_matiere)
            execute_query(query, params)
            print(f"Matière mise à jour : {self.discipline} (ID: {self.numero_matiere})")
        return self.numero_matiere

    def delete(self):
        """
        Supprime la matière actuelle de la base de données.
        """
        if self.numero_matiere is not None:
            query = f"DELETE FROM {self.TABLE_NAME} WHERE numero_matiere = ?"
            execute_query(query, (self.numero_matiere,))
            print(f"Matière supprimée : {self.discipline} (ID: {self.numero_matiere})")
            self.numero_matiere = None
        else:
            print("Impossible de supprimer une matière non persistée.")

    @classmethod
    def get_by_id(cls, numero_matiere):
        """
        Récupère une matière par son ID.
        """
        query = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_matiere = ?"
        result = fetch_one(query, (numero_matiere,))
        if result:
            return cls(
                numero_matiere=result['numero_matiere'],
                numero_classe=result['numero_classe'],
                numero_enseignant=result['numero_enseignant'],
                discipline=result['discipline']
            )
        return None

    @classmethod
    def get_by_enseignant(cls, numero_enseignant):
        """
        Récupère toutes les matières enseignées par un enseignant donné.
        """
        query = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_enseignant = ?"
        results = fetch_all(query, (numero_enseignant,))
        return [cls(
            numero_matiere=row['numero_matiere'],
            numero_classe=row['numero_classe'],
            numero_enseignant=row['numero_enseignant'],
            discipline=row['discipline']
        ) for row in results]
    
    @classmethod
    def get_all_with_details(cls):
        """
        Récupère toutes les matières avec les détails de la classe et de l'enseignant.
        """
        query = f"""
            SELECT m.numero_matiere, m.discipline, c.nom_classe, e.prenom_enseignant, e.nom_enseignant
            FROM {cls.TABLE_NAME} m
            LEFT JOIN Classe c ON m.numero_classe = c.numero_classe
            LEFT JOIN Enseignant e ON m.numero_enseignant = e.numero_enseignant
        """
        results = fetch_all(query)
        return results

    @classmethod
    def get_all(cls):
        """
        Récupère toutes les matières de la base de données.
        """
        query = f"SELECT * FROM {cls.TABLE_NAME}"
        results = fetch_all(query)
        return [cls(
            numero_matiere=row['numero_matiere'],
            numero_classe=row['numero_classe'],
            numero_enseignant=row['numero_enseignant'],
            discipline=row['discipline']
        ) for row in results]

    def get_classe(self):
        """
        Récupère la classe associée à cette matière.
        """
        from models.classe import Classe # Import local
        return Classe.get_by_id(self.numero_classe)

    def get_enseignant(self):
        """
        Récupère l'enseignant associé à cette matière.
        """
        from models.enseignant import Enseignant # Import local
        return Enseignant.get_by_id(self.numero_enseignant)

    def __repr__(self):
        return f"<Matiere {self.numero_matiere}: {self.discipline} (Classe: {self.numero_classe}, Enseignant: {self.numero_enseignant})>"

# --- Test de la classe Matiere ---
if __name__ == "__main__":
    print("--- Test de la classe Matiere ---")

    # Création d'une nouvelle matière (nécessite une classe et un enseignant existants)
    # Assurez-vous que les IDs 1 existent dans vos tables Classe et Enseignant (via create_db.py)
    print("\nCréation et sauvegarde d'une nouvelle matière (Physique)...")
    nouvelle_matiere = Matiere(numero_classe=1, numero_enseignant=1, discipline="Physique")
    nouvelle_matiere.save()
    print(f"Nouvelle matière: {nouvelle_matiere}")

    # Récupération de toutes les matières
    print("\nRécupération de toutes les matières...")
    matieres = Matiere.get_all()
    for m in matieres:
        print(m)

    # Récupération d'une matière par ID et mise à jour
    print(f"\nRécupération de la matière {nouvelle_matiere.numero_matiere} et mise à jour...")
    matiere_a_modifier = Matiere.get_by_id(nouvelle_matiere.numero_matiere)
    if matiere_a_modifier:
        matiere_a_modifier.discipline = "Chimie"
        matiere_a_modifier.save()
        print(f"Matière modifiée: {matiere_a_modifier}")

    # Récupération de la classe et de l'enseignant liés
    if matiere_a_modifier:
        print(f"\nInformations liées pour la matière '{matiere_a_modifier.discipline}':")
        classe_liee = matiere_a_modifier.get_classe()
        if classe_liee:
            print(f"- Classe: {classe_liee.nom_classe} ({classe_liee.annee_scolaire})")
        
        # Pour tester get_enseignant, il faut que models/enseignant.py existe
        # et que la classe Enseignant soit définie. Nous le ferons ensuite.
        # Pour l'instant, cela pourrait échouer si Enseignant n'est pas prêt.
        try:
            enseignant_lie = matiere_a_modifier.get_enseignant()
            if enseignant_lie:
                print(f"- Enseignant: {enseignant_lie.prenom_enseignant} {enseignant_lie.nom_enseignant}")
            else:
                print("- Enseignant non trouvé pour cette matière.")
        except Exception as e:
            print(f"- Erreur lors de la récupération de l'enseignant (la classe Enseignant n'est peut-être pas encore définie) : {e}")

    # Suppression de la matière de test
    print(f"\nSuppression de la matière '{nouvelle_matiere.discipline}'...")
    nouvelle_matiere.delete()
    matiere_supprimee = Matiere.get_by_id(nouvelle_matiere.numero_matiere)
    if matiere_supprimee is None:
        print("Matière supprimée avec succès.")
    else:
        print("Échec de la suppression de la matière.")

    print("\n--- Fin du test de la classe Matiere ---")