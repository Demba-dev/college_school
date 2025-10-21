from db.db_manager import execute_query, fetch_all, fetch_one
from models.famille import Famille
from models.ville import Ville # Import Ville for the new method

class Eleve:
    """
    Représente un élève dans le système de gestion scolaire.
    """
    def __init__(self, numero_famille, nom_eleve, prenom_eleve, date_de_naissance, numero_eleve=None):
        self.numero_eleve = numero_eleve
        self.numero_famille = numero_famille # Clé étrangère vers Famille
        self.nom_eleve = nom_eleve
        self.prenom_eleve = prenom_eleve
        self.date_de_naissance = date_de_naissance # Format 'YYYY-MM-DD'

    def save(self):
        """Sauvegarde ou met à jour l'élève."""
        if self.numero_eleve is None:
            sql = "INSERT INTO Eleve (numero_famille, nom_eleve, prenom_eleve, date_de_naissance) VALUES (?, ?, ?, ?)"
            params = (self.numero_famille, self.nom_eleve, self.prenom_eleve, self.date_de_naissance)
            new_id = execute_query(sql, params)
            if new_id:
                self.numero_eleve = new_id
                print(f"Élève '{self.prenom_eleve} {self.nom_eleve}' ajouté avec succès. ID: {self.numero_eleve}")
                return True
            print(f"Échec de l'ajout de l'élève '{self.prenom_eleve} {self.nom_eleve}'.")
            return False
        else:
            sql = "UPDATE Eleve SET numero_famille = ?, nom_eleve = ?, prenom_eleve = ?, date_de_naissance = ? WHERE numero_eleve = ?"
            params = (self.numero_famille, self.nom_eleve, self.prenom_eleve, self.date_de_naissance, self.numero_eleve)
            execute_query(sql, params)
            print(f"Élève '{self.prenom_eleve} {self.nom_eleve}' (ID: {self.numero_eleve}) mis à jour avec succès.")
            return True

    def delete(self):
        """
        Supprime l'élève.
        ATTENTION: Cela peut échouer si des notes ou des inscriptions en classe
        sont liées à cet élève.
        """
        if self.numero_eleve is not None:
            sql = "DELETE FROM Eleve WHERE numero_eleve = ?"
            params = (self.numero_eleve,)
            execute_query(sql, params)
            print(f"Élève '{self.prenom_eleve} {self.nom_eleve}' (ID: {self.numero_eleve}) supprimé avec succès.")
            return True
        print(f"Impossible de supprimer l'élève, car l'ID n'est pas défini.")
        return False

    @classmethod
    def get_all(cls):
        """Récupère tous les élèves."""
        sql = "SELECT * FROM Eleve ORDER BY nom_eleve, prenom_eleve"
        rows = fetch_all(sql)
        return [cls(row['numero_famille'], row['nom_eleve'], row['prenom_eleve'], row['date_de_naissance'], row['numero_eleve']) for row in rows]

    @classmethod
    def get_by_id(cls, numero_eleve):
        """Récupère un élève par son ID."""
        sql = "SELECT * FROM Eleve WHERE numero_eleve = ?"
        params = (numero_eleve,)
        row = fetch_one(sql, params)
        if row:
            return cls(row['numero_famille'], row['nom_eleve'], row['prenom_eleve'], row['date_de_naissance'], row['numero_eleve'])
        return None
    
    @classmethod
    def get_by_famille(cls, numero_famille):
        """Récupère tous les élèves d'une famille donnée."""
        sql = "SELECT * FROM Eleve WHERE numero_famille = ? ORDER BY nom_eleve, prenom_eleve"
        params = (numero_famille,)
        rows = fetch_all(sql, params)
        return [cls(row['numero_famille'], row['nom_eleve'], row['prenom_eleve'], row['date_de_naissance'], row['numero_eleve']) for row in rows]

    def get_famille(self):
        """Retourne l'objet Famille lié à cet élève."""
        return Famille.get_by_id(self.numero_famille)

    def get_notes(self):
        """
        Récupère toutes les notes de cet élève.
        Nécessite que la classe Note soit définie et importée.
        """
        from models.note import Note # Importation locale
        return Note.get_notes_by_eleve(self.numero_eleve)
    
    def get_classes_inscrits(self):
        """
        Récupère toutes les classes auxquelles cet élève est inscrit.
        Nécessite que la classe Classe et ClasseEleve soient définies et importées.
        """
        from models.classe_eleve import ClasseEleve # Importation locale
        return ClasseEleve.get_classes_by_eleve(self.numero_eleve)

    @classmethod
    def get_all_with_famille_and_ville(cls):
        """
        Récupère tous les élèves avec les informations de leur famille et de leur ville.
        """
        sql = """
        SELECT
            e.numero_eleve,
            e.nom_eleve,
            e.prenom_eleve,
            e.date_de_naissance,
            f.numero_famille,
            f.nom_responsable,
            f.adresse,
            v.nom_ville
        FROM Eleve e
        JOIN Famille f ON e.numero_famille = f.numero_famille
        JOIN Ville v ON f.code_ville = v.code_ville
        ORDER BY e.nom_eleve, e.prenom_eleve
        """
        rows = fetch_all(sql)
        # Note: We return dictionaries here as the view expects them in that format.
        # If we were to return Eleve objects, we'd need to map them.
        return rows

    def __repr__(self):
        return f"Eleve(id={self.numero_eleve}, nom='{self.nom_eleve} {self.prenom_eleve}', famille_id={self.numero_famille})"

# --- Test du modèle Eleve ---
if __name__ == "__main__":
    print("--- Test du modèle Eleve ---")

    # Assurez-vous d'avoir au moins une famille dans la DB (ID 1 = Famille Dupont)
    famille_dupont = Famille.get_by_id(1)
    if not famille_dupont:
        print("Famille Dupont (ID 1) non trouvée. Veuillez vérifier create_db.py ou ajouter une famille.")
        # Tentative de créer une ville et une famille si elles n'existent pas
        # Ensure Ville and Famille classes are available for this test block
        try:
            from models.ville import Ville
            ville_default = Ville.get_by_name("Paris")
            if not ville_default:
                ville_default = Ville("Paris", "75001")
                ville_default.save()
            if ville_default:
                famille_dupont = Famille("Default", "Famille", "Default Adr", ville_default.code_ville, "0000000000", numero_famille=1)
                famille_dupont.save()
                famille_dupont = Famille.get_by_id(1) # Re-fetch pour s'assurer que l'ID est correct
                if not famille_dupont:
                    print("Impossible de créer la famille par défaut. Les tests Eleve peuvent échouer.")
        except ImportError:
            print("Modèles Ville ou Famille non trouvés. Impossible de créer la famille par défaut pour les tests.")
    
    if famille_dupont:
        test_created = False  # Flag pour tracker si l'élève de test a été créé avec succès
        
        # 1. Créer et sauvegarder un nouvel élève
        print("\nCréation et sauvegarde d'un nouvel élève...")
        eleve_test = Eleve(famille_dupont.numero_famille, "Test", "Elodie", "2011-03-22")
        if eleve_test.save():
            print(f"Nouvel élève créé: {eleve_test}")
            test_created = True

        # 2. Récupérer tous les élèves
        print("\nRécupération de tous les élèves:")
        eleves = Eleve.get_all()
        for e in eleves:
            famille = e.get_famille()  # Appel unique à get_famille() pour éviter les requêtes redondantes
            nom_responsable = famille.nom_responsable if famille else 'N/A'
            print(f"{e} - Famille: {nom_responsable}")

        # 3. Récupérer un élève par son ID (prenons l'ID 1 de nos données d'exemple, Lucas Dupont)
        print("\nRécupération de Lucas Dupont par ID (ID 1):")
        lucas = Eleve.get_by_id(1)
        if lucas:
            print(f"Élève trouvé: {lucas}")
            famille_lucas = lucas.get_famille()  # Appel unique avec protection null
            if famille_lucas:
                print(f"  Famille associée: {famille_lucas.nom_responsable}")
            else:
                print(f"  Famille associée: N/A")
            
            # 4. Modifier un élève existant
            print("\nMise à jour de la date de naissance de Lucas Dupont...")
            lucas.date_de_naissance = "2010-05-16"
            lucas.save()
            lucas_updated = Eleve.get_by_id(1)
            print(f"Lucas Dupont mis à jour: {lucas_updated}")
        else:
            print("Lucas Dupont non trouvé. Assurez-vous que les données d'exemple ont été chargées.")
        
        # 5. Récupérer les élèves de la famille Dupont (ID 1)
        print("\nRécupération des élèves de la Famille Dupont (ID 1):")
        eleves_dupont = Eleve.get_by_famille(1)
        for e in eleves_dupont:
            print(f"  -> {e}")

        # 6. Supprimer l'élève de test (seulement s'il a été créé avec succès)
        if test_created:
            print(f"\nSuppression de l'élève {eleve_test.prenom_eleve} {eleve_test.nom_eleve}...")
            if eleve_test.delete():
                print(f"Élève {eleve_test.prenom_eleve} {eleve_test.nom_eleve} supprimé avec succès.")
            else:
                print(f"Échec de la suppression de l'élève {eleve_test.prenom_eleve} {eleve_test.nom_eleve}.")
                print("Assurez-vous qu'aucune note ou inscription n'est liée à cet élève si la suppression échoue.")
        else:
            print(f"\nSkip suppression: l'élève de test n'a pas été créé avec succès.")

    print("\n--- Fin du test du modèle Eleve ---")
