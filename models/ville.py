from db.db_manager import execute_query, fetch_all, fetch_one

class Ville:
    """
    Représente une ville dans le système de gestion scolaire.
    Gère la persistance (CRUD) pour l'entité Ville.
    """
    def __init__(self, nom_ville, code_postal, code_ville=None):
        self.code_ville = code_ville  # Sera None pour une nouvelle ville, défini après insertion
        self.nom_ville = nom_ville
        self.code_postal = code_postal

    def save(self):
        """
        Sauvegarde l'instance de Ville dans la base de données.
        Si code_ville est None, c'est une nouvelle ville (INSERT).
        Sinon, c'est une ville existante (UPDATE).
        """
        if self.code_ville is None:
            # INSERT nouvelle ville
            sql = "INSERT INTO Ville (nom_ville, code_postal) VALUES (?, ?)"
            params = (self.nom_ville, self.code_postal)
            new_id = execute_query(sql, params)
            if new_id:
                self.code_ville = new_id
                print(f"Ville '{self.nom_ville}' ajoutée avec succès. ID: {self.code_ville}")
                return True
            else:
                print(f"Échec de l'ajout de la ville '{self.nom_ville}'.")
                return False
        else:
            # UPDATE ville existante
            sql = "UPDATE Ville SET nom_ville = ?, code_postal = ? WHERE code_ville = ?"
            params = (self.nom_ville, self.code_postal, self.code_ville)
            execute_query(sql, params)
            print(f"Ville '{self.nom_ville}' (ID: {self.code_ville}) mise à jour avec succès.")
            return True

    def delete(self):
        """
        Supprime l'instance de Ville de la base de données.
        """
        if self.code_ville is not None:
            sql = "DELETE FROM Ville WHERE code_ville = ?"
            params = (self.code_ville,)
            execute_query(sql, params)
            print(f"Ville '{self.nom_ville}' (ID: {self.code_ville}) supprimée avec succès.")
            return True
        print(f"Impossible de supprimer la ville, car l'ID n'est pas défini.")
        return False

    @classmethod
    def get_all(cls):
        """
        Récupère toutes les villes de la base de données.
        Retourne une liste d'instances de Ville.
        """
        sql = "SELECT code_ville, nom_ville, code_postal FROM Ville ORDER BY nom_ville"
        rows = fetch_all(sql)
        return [cls(row['nom_ville'], row['code_postal'], row['code_ville']) for row in rows]

    @classmethod
    def get_by_id(cls, code_ville):
        """
        Récupère une ville spécifique par son ID.
        Retourne une instance de Ville ou None si non trouvée.
        """
        sql = "SELECT code_ville, nom_ville, code_postal FROM Ville WHERE code_ville = ?"
        params = (code_ville,)
        row = fetch_one(sql, params)
        if row:
            return cls(row['nom_ville'], row['code_postal'], row['code_ville'])
        return None

    @classmethod
    def get_by_name(cls, nom_ville):
        """
        Récupère une ville spécifique par son nom.
        Retourne une instance de Ville ou None si non trouvée.
        """
        sql = "SELECT code_ville, nom_ville, code_postal FROM Ville WHERE nom_ville = ?"
        params = (nom_ville,)
        row = fetch_one(sql, params)
        if row:
            return cls(row['nom_ville'], row['code_postal'], row['code_ville'])
        return None

    def __repr__(self):
        """
        Représentation string de l'objet Ville pour le débogage.
        """
        return f"Ville(code_ville={self.code_ville}, nom_ville='{self.nom_ville}', code_postal='{self.code_postal}')"

# --- Test du modèle Ville (à exécuter uniquement pour le développement/test) ---
if __name__ == "__main__":
    print("--- Test du modèle Ville ---")

    # 1. Créer et sauvegarder une nouvelle ville
    print("\nCréation et sauvegarde d'une nouvelle ville...")
    nouvelle_ville = Ville("Marseille", "13001")
    if nouvelle_ville.save():
        print(f"Nouvelle ville créée: {nouvelle_ville}")

    # 2. Récupérer toutes les villes
    print("\nRécupération de toutes les villes:")
    villes = Ville.get_all()
    for ville in villes:
        print(ville)

    # 3. Récupérer une ville par son ID (prenons l'ID de Paris, qui est 1)
    print("\nRécupération de Paris par ID (ID 1):")
    paris = Ville.get_by_id(1)
    if paris:
        print(f"Ville trouvée: {paris}")
        # 4. Modifier une ville existante
        print("\nMise à jour du code postal de Paris...")
        paris.code_postal = "75000"
        paris.save()
        paris_updated = Ville.get_by_id(1)
        print(f"Paris mis à jour: {paris_updated}")
    else:
        print("Paris non trouvé. Assurez-vous que les données d'exemple ont été chargées.")

    # 5. Récupérer une ville par son nom (la nouvelle ville créée)
    print("\nRécupération de Marseille par nom:")
    marseille = Ville.get_by_name("Marseille")
    if marseille:
        print(f"Ville trouvée: {marseille}")
        # 6. Supprimer une ville
        print("\nSuppression de Marseille...")
        marseille.delete()
        
        # Vérifier si elle est vraiment supprimée
        marseille_deleted = Ville.get_by_name("Marseille")
        if marseille_deleted is None:
            print("Marseille supprimée avec succès.")
        else:
            print("Échec de la suppression de Marseille.")
    else:
        print("Marseille non trouvée pour la suppression.")
    
    # Tentative de recréer Marseille pour s'assurer que ça marche après suppression
    print("\nTentative de recréer Marseille...")
    nouvelle_marseille = Ville("Marseille", "13001")
    if nouvelle_marseille.save():
        print(f"Marseille recréée: {nouvelle_marseille}")

    print("\n--- Fin du test du modèle Ville ---")