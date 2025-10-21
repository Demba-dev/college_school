from db.db_manager import execute_query, fetch_all, fetch_one
from models.ville import Ville # Importation pour gérer la relation avec Ville

class Famille:
    """
    Représente une famille dans le système de gestion scolaire.
    Gère la persistance (CRUD) et les relations.
    """
    def __init__(self, prenom_responsable, nom_responsable, adresse, code_ville, telephone, numero_famille=None):
        self.numero_famille = numero_famille
        self.prenom_responsable = prenom_responsable
        self.nom_responsable = nom_responsable
        self.adresse = adresse
        self.code_ville = code_ville # Clé étrangère vers Ville
        self.telephone = telephone

    def save(self):
        """
        Sauvegarde ou met à jour l'instance de Famille dans la base de données.
        """
        if self.numero_famille is None:
            sql = "INSERT INTO Famille (prenom_responsable, nom_responsable, adresse, code_ville, telephone) VALUES (?, ?, ?, ?, ?)"
            params = (self.prenom_responsable, self.nom_responsable, self.adresse, self.code_ville, self.telephone)
            new_id = execute_query(sql, params)
            if new_id:
                self.numero_famille = new_id
                print(f"Famille '{self.nom_responsable}' ajoutée avec succès. ID: {self.numero_famille}")
                return True
            print(f"Échec de l'ajout de la famille '{self.nom_responsable}'.")
            return False
        else:
            sql = "UPDATE Famille SET prenom_responsable = ?, nom_responsable = ?, adresse = ?, code_ville = ?, telephone = ? WHERE numero_famille = ?"
            params = (self.prenom_responsable, self.nom_responsable, self.adresse, self.code_ville, self.telephone, self.numero_famille)
            execute_query(sql, params)
            print(f"Famille '{self.nom_responsable}' (ID: {self.numero_famille}) mise à jour avec succès.")
            return True

    def delete(self):
        """
        Supprime l'instance de Famille de la base de données.
        ATTENTION: Cela peut échouer si des élèves sont liés à cette famille (contrainte de clé étrangère).
        Il faudrait d'abord supprimer ou réassigner les élèves.
        """
        if self.numero_famille is not None:
            sql = "DELETE FROM Famille WHERE numero_famille = ?"
            params = (self.numero_famille,)
            execute_query(sql, params)
            print(f"Famille '{self.nom_responsable}' (ID: {self.numero_famille}) supprimée avec succès.")
            return True
        print(f"Impossible de supprimer la famille, car l'ID n'est pas défini.")
        return False

    @classmethod
    def get_all(cls):
        """Récupère toutes les familles."""
        sql = "SELECT numero_famille, prenom_responsable, nom_responsable, adresse, code_ville, telephone FROM Famille ORDER BY nom_responsable, prenom_responsable"
        rows = fetch_all(sql)
        return [cls(row['prenom_responsable'], row['nom_responsable'], row['adresse'], row['code_ville'], row['telephone'], row['numero_famille']) for row in rows]

    @classmethod
    def get_by_id(cls, numero_famille):
        """Récupère une famille par son ID."""
        sql = "SELECT numero_famille, prenom_responsable, nom_responsable, adresse, code_ville, telephone FROM Famille WHERE numero_famille = ?"
        params = (numero_famille,)
        row = fetch_one(sql, params)
        if row:
            return cls(row['prenom_responsable'], row['nom_responsable'], row['adresse'], row['code_ville'], row['telephone'], row['numero_famille'])
        return None
    
    @classmethod
    def get_all_with_ville_nom(cls):
        """Récupère toutes les familles avec le nom de leur ville."""
        sql = """
        SELECT f.numero_famille, f.prenom_responsable, f.nom_responsable, 
            f.adresse, f.code_ville, f.telephone, v.nom_ville
        FROM Famille f
        JOIN Ville v ON f.code_ville = v.code_ville
        ORDER BY f.nom_responsable, f.prenom_responsable
        """
        rows = fetch_all(sql)
        return rows  # Retourne une liste de dictionnaires avec tous les champs, y compris ville_nom

    def get_ville(self):
        """Retourne l'objet Ville lié à cette famille."""
        return Ville.get_by_id(self.code_ville)
    
    # Méthode pour récupérer les élèves de cette famille (nécessitera le modèle Eleve)
    def get_eleves(self):
        """
        Récupère tous les élèves associés à cette famille.
        Nécessite que la classe Eleve soit définie et importée.
        """
        from models.eleve import Eleve # Importation locale pour éviter la dépendance circulaire
        return Eleve.get_by_famille(self.numero_famille)

    def __repr__(self):
        return f"Famille(id={self.numero_famille}, resp='{self.prenom_responsable} {self.nom_responsable}', ville_id={self.code_ville})"

# --- Test du modèle Famille ---
if __name__ == "__main__":
    print("--- Test du modèle Famille ---")

    # Assurez-vous d'avoir au moins une ville dans la DB
    ville_paris = Ville.get_by_name("Paris")
    if not ville_paris:
        print("Paris non trouvé, créons-le pour le test.")
        ville_paris = Ville("Paris", "75001")
        ville_paris.save()
        
    ville_lyon = Ville.get_by_name("Lyon")
    if not ville_lyon:
        print("Lyon non trouvé, créons-le pour le test.")
        ville_lyon = Ville("Lyon", "69001")
        ville_lyon.save()

    if ville_paris:
        # 1. Créer et sauvegarder une nouvelle famille
        print("\nCréation et sauvegarde d'une nouvelle famille...")
        famille_test = Famille("Albert", "Einstein", "Rue de la Théorie", ville_paris.code_ville, "0011223344")
        test_created = famille_test.save()
        if test_created:
            print(f"Nouvelle famille créée: {famille_test}")

        # 2. Récupérer toutes les familles
        print("\nRécupération de toutes les familles:")
        familles = Famille.get_all()
        for f in familles:
            ville = f.get_ville()  # ✅ Une seule fois
            ville_nom = ville.nom_ville if ville else 'N/A'
            print(f"{f} - Ville: {ville_nom}")

        # 3. Récupérer une famille par son ID
        print("\nRécupération de la famille Dupont par ID (ID 1):")
        famille_dupont = Famille.get_by_id(1)
        if famille_dupont:
            print(f"Famille trouvée: {famille_dupont}")
            ville = famille_dupont.get_ville()  # ✅ Une seule fois
            ville_nom = ville.nom_ville if ville else 'N/A'
            print(f"  Ville associée: {ville_nom}")
            
            # 4. Modifier une famille existante
            print("\nMise à jour du téléphone de la famille Dupont...")
            famille_dupont.telephone = "0102030405"
            famille_dupont.save()
            famille_dupont_updated = Famille.get_by_id(1)
            print(f"Famille Dupont mise à jour: {famille_dupont_updated}")
        else:
            print("Famille Dupont non trouvée. Assurez-vous que les données d'exemple ont été chargées.")
        
        # 5. Supprimer la famille de test (seulement si elle a été créée)
        if test_created:
            print(f"\nSuppression de la famille {famille_test.nom_responsable}...")
            if famille_test.delete():
                print(f"Famille {famille_test.nom_responsable} supprimée avec succès.")
            else:
                print(f"Échec de la suppression de la famille {famille_test.nom_responsable}.")

    print("\n--- Fin du test du modèle Famille ---")