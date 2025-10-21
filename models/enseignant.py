from db.db_manager import execute_query, fetch_all, fetch_one
from models.ville import Ville # Importation pour gérer la relation avec Ville

class Enseignant:
    """
    Représente un enseignant dans le système de gestion scolaire.
    """
    def __init__(self, prenom_enseignant, nom_enseignant, adresse, code_ville, telephone, email, numero_enseignant=None):
        self.numero_enseignant = numero_enseignant
        self.prenom_enseignant = prenom_enseignant
        self.nom_enseignant = nom_enseignant
        self.adresse = adresse
        self.code_ville = code_ville
        self.telephone = telephone
        self.email = email

    def save(self):
        """Sauvegarde ou met à jour l'enseignant."""
        if self.numero_enseignant is None:
            sql = "INSERT INTO Enseignant (prenom_enseignant, nom_enseignant, adresse, code_ville, telephone, email) VALUES (?, ?, ?, ?, ?, ?)"
            params = (self.prenom_enseignant, self.nom_enseignant, self.adresse, self.code_ville, self.telephone, self.email)
            new_id = execute_query(sql, params)
            if new_id:
                self.numero_enseignant = new_id
                print(f"Enseignant '{self.nom_enseignant}' ajouté avec succès. ID: {self.numero_enseignant}")
                return True
            print(f"Échec de l'ajout de l'enseignant '{self.nom_enseignant}'.")
            return False
        else:
            sql = "UPDATE Enseignant SET prenom_enseignant = ?, nom_enseignant = ?, adresse = ?, code_ville = ?, telephone = ?, email = ? WHERE numero_enseignant = ?"
            params = (self.prenom_enseignant, self.nom_enseignant, self.adresse, self.code_ville, self.telephone, self.email, self.numero_enseignant)
            execute_query(sql, params)
            print(f"Enseignant '{self.nom_enseignant}' (ID: {self.numero_enseignant}) mis à jour avec succès.")
            return True

    def delete(self):
        """
        Supprime l'enseignant.
        ATTENTION: Cela peut échouer si des matières sont liées à cet enseignant.
        """
        if self.numero_enseignant is not None:
            sql = "DELETE FROM Enseignant WHERE numero_enseignant = ?"
            params = (self.numero_enseignant,)
            execute_query(sql, params)
            print(f"Enseignant '{self.nom_enseignant}' (ID: {self.numero_enseignant}) supprimé avec succès.")
            return True
        print(f"Impossible de supprimer l'enseignant, car l'ID n'est pas défini.")
        return False

    @classmethod
    def get_all(cls):
        """Récupère tous les enseignants."""
        sql = "SELECT * FROM Enseignant ORDER BY nom_enseignant, prenom_enseignant"
        rows = fetch_all(sql)
        return [cls(row['prenom_enseignant'], row['nom_enseignant'], row['adresse'], row['code_ville'], row['telephone'], row['email'], row['numero_enseignant']) for row in rows]
    

    @classmethod
    def get_all_with_ville_nom(cls):
        """Récupère tous les enseignants avec le nom de leur ville."""
        sql = """
        SELECT e.*, v.nom_ville 
        FROM Enseignant e
        LEFT JOIN Ville v ON e.code_ville = v.code_ville
        ORDER BY e.nom_enseignant, e.prenom_enseignant
        """
        return fetch_all(sql)

    @classmethod
    def get_by_id(cls, numero_enseignant):
        """Récupère un enseignant par son ID."""
        sql = "SELECT * FROM Enseignant WHERE numero_enseignant = ?"
        params = (numero_enseignant,)
        row = fetch_one(sql, params)
        if row:
            return cls(row['prenom_enseignant'], row['nom_enseignant'], row['adresse'], row['code_ville'], row['telephone'], row['email'], row['numero_enseignant'])
        return None
    
    def get_ville(self):
        """Retourne l'objet Ville lié à cet enseignant."""
        return Ville.get_by_id(self.code_ville)
    
    

    

    def get_matieres_enseignees(self):
        """
        Récupère toutes les matières enseignées par cet enseignant.
        Nécessite que la classe Matiere soit définie et importée.
        """
        from models.matiere import Matiere # Importation locale
        return Matiere.get_by_enseignant(self.numero_enseignant)

    def __repr__(self):
        return f"Enseignant(id={self.numero_enseignant}, nom='{self.nom_enseignant}', email='{self.email}')"

# --- Test du modèle Enseignant ---
if __name__ == "__main__":
    print("--- Test du modèle Enseignant ---")

    # Assurez-vous d'avoir au moins une ville dans la DB
    ville_paris = Ville.get_by_name("Paris")
    if not ville_paris:
        ville_paris = Ville("Paris", "75001")
        ville_paris.save()
    
    if ville_paris:
        # 1. Créer et sauvegarder un nouvel enseignant
        print("\nCréation et sauvegarde d'un nouvel enseignant...")
        enseignant_test = Enseignant("Marie", "Curie", "Rue de la Science", ville_paris.code_ville, "0607080910", "marie.curie@ecole.fr")
        if enseignant_test.save():
            print(f"Nouvel enseignant créé: {enseignant_test}")

        # 2. Récupérer tous les enseignants
        print("\nRécupération de tous les enseignants:")
        enseignants = Enseignant.get_all()
        for e in enseignants:
            ville = e.get_ville()
            nom_ville = ville.nom_ville if ville else "N/A"
            print(f"{e} - Ville: {nom_ville}")

        # 3. Récupérer un enseignant par son ID (prenons l'ID 1 de nos données d'exemple)
        print("\nRécupération de Pierre Enseignant par ID (ID 1):")
        pierre = Enseignant.get_by_id(1)
        if pierre:
            print(f"Enseignant trouvé: {pierre}")
            # 4. Modifier un enseignant existant
            print("\nMise à jour du téléphone de Pierre Enseignant...")
            pierre.telephone = "0600000000"
            pierre.save()
            pierre_updated = Enseignant.get_by_id(1)
            print(f"Pierre Enseignant mis à jour: {pierre_updated}")
        else:
            print("Pierre Enseignant non trouvé. Assurez-vous que les données d'exemple ont été chargées.")
        
        # 5. Supprimer l'enseignant de test
        print(f"\nSuppression de l'enseignant {enseignant_test.nom_enseignant}...")
        if enseignant_test.delete():
            print(f"Enseignant {enseignant_test.nom_enseignant} supprimé avec succès.")
        else:
            print(f"Échec de la suppression de l'enseignant {enseignant_test.nom_enseignant}.")
            print("Assurez-vous qu'aucune matière n'est liée à cet enseignant si la suppression échoue.")

    print("\n--- Fin du test du modèle Enseignant ---")