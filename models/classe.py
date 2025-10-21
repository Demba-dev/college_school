from db.db_manager import execute_query, fetch_all, fetch_one

class Classe:
    TABLE_NAME = "Classe"

    def __init__(self, nom_classe, annee_scolaire=None, remarques_classe=None, numero_classe=None):
        self.numero_classe = numero_classe
        self.nom_classe = nom_classe
        self.annee_scolaire = annee_scolaire
        self.remarques_classe = remarques_classe

    def save(self):
        """
        Sauvegarde une nouvelle classe ou met à jour une classe existante dans la base de données.
        """
        if self.numero_classe is None:
            # Nouvelle classe
            query = f"""
                INSERT INTO {self.TABLE_NAME} (nom_classe, annee_scolaire, remarques_classe)
                VALUES (?, ?, ?)
            """
            params = (self.nom_classe, self.annee_scolaire, self.remarques_classe)
            self.numero_classe = execute_query(query, params)
            print(f"Nouvelle classe créée : {self.nom_classe} (ID: {self.numero_classe})")
        else:
            # Mise à jour d'une classe existante
            query = f"""
                UPDATE {self.TABLE_NAME}
                SET nom_classe = ?, annee_scolaire = ?, remarques_classe = ?
                WHERE numero_classe = ?
            """
            params = (self.nom_classe, self.annee_scolaire, self.remarques_classe, self.numero_classe)
            execute_query(query, params)
            print(f"Classe mise à jour : {self.nom_classe} (ID: {self.numero_classe})")
        return self.numero_classe

    def delete(self):
        """
        Supprime la classe actuelle de la base de données.
        """
        if self.numero_classe is not None:
            query = f"DELETE FROM {self.TABLE_NAME} WHERE numero_classe = ?"
            execute_query(query, (self.numero_classe,))
            print(f"Classe supprimée : {self.nom_classe} (ID: {self.numero_classe})")
            self.numero_classe = None
        else:
            print("Impossible de supprimer une classe non persistée.")

    @classmethod
    def get_by_id(cls, numero_classe):
        """
        Récupère une classe par son ID.
        """
        query = f"SELECT * FROM {cls.TABLE_NAME} WHERE numero_classe = ?"
        result = fetch_one(query, (numero_classe,))
        if result:
            return cls(
                numero_classe=result['numero_classe'],
                nom_classe=result['nom_classe'],
                annee_scolaire=result['annee_scolaire'],
                remarques_classe=result['remarques_classe']
            )
        return None

    @classmethod
    def get_all(cls):
        """
        Récupère toutes les classes de la base de données.
        """
        query = f"SELECT * FROM {cls.TABLE_NAME}"
        results = fetch_all(query)
        return [cls(
            numero_classe=row['numero_classe'],
            nom_classe=row['nom_classe'],
            annee_scolaire=row['annee_scolaire'],
            remarques_classe=row['remarques_classe']
        ) for row in results]

    def get_eleves(self):
        """
        Récupère tous les élèves inscrits dans cette classe.
        """
        from models.eleve import Eleve # Import local pour éviter les imports circulaires
        query = """
            SELECT e.* FROM Eleve e
            JOIN Classe_Eleve ce ON e.numero_eleve = ce.numero_eleve
            WHERE ce.numero_classe = ?
        """
        results = fetch_all(query, (self.numero_classe,))
        return [Eleve(**row) for row in results] # Utilise Eleve(**row) si Eleve gère bien les kwargs

    def get_matieres(self):
        """
        Récupère toutes les matières enseignées dans cette classe.
        """
        from models.matiere import Matiere # Import local
        query = f"SELECT * FROM {Matiere.TABLE_NAME} WHERE numero_classe = ?"
        results = fetch_all(query, (self.numero_classe,))
        return [Matiere(**row) for row in results]
    
    def __repr__(self):
        return f"<Classe {self.numero_classe}: {self.nom_classe} ({self.annee_scolaire})>"

# --- Test de la classe Classe ---
if __name__ == "__main__":
    print("--- Test de la classe Classe ---")

    # Création d'une nouvelle classe
    print("\nCréation d'une nouvelle classe (6ème C)...")
    nouvelle_classe = Classe(nom_classe="6ème C", annee_scolaire="2023-2024", remarques_classe="Nouvelle classe créée pour test.")
    nouvelle_classe.save()
    print(f"Nouvelle classe: {nouvelle_classe}")

    # Récupération de toutes les classes
    print("\nRécupération de toutes les classes...")
    classes = Classe.get_all()
    for c in classes:
        print(c)

    # Récupération d'une classe par ID et mise à jour
    print(f"\nRécupération de la classe {nouvelle_classe.numero_classe} et mise à jour...")
    classe_a_modifier = Classe.get_by_id(nouvelle_classe.numero_classe)
    if classe_a_modifier:
        classe_a_modifier.remarques_classe = "Remarques mises à jour."
        classe_a_modifier.save()
        print(f"Classe modifiée: {classe_a_modifier}")

    # Récupération des élèves d'une classe (pour cela, nous aurons besoin de Eleve et Classe_Eleve)
    # Pour le test, nous allons simuler un élève dans la 6ème A (ID 1)
    # Assurez-vous d'avoir des données d'exemple pour Classe_Eleve et Eleve dans create_db.py
    classe_6eme_A = Classe.get_by_id(1) # ID 1 est la 6ème A d'après create_db.py
    if classe_6eme_A:
        print(f"\nÉlèves de la {classe_6eme_A.nom_classe}:")
        eleves_6eme_A = classe_6eme_A.get_eleves()
        for eleve in eleves_6eme_A:
            print(f"- {eleve.prenom_eleve} {eleve.nom_eleve}")
    else:
        print("La classe 6ème A (ID 1) n'a pas été trouvée. Vérifiez create_db.py.")


    # Récupération des matières d'une classe (pour cela, nous aurons besoin de Matiere)
    # Pour le test, nous allons simuler des matières pour la 6ème A (ID 1)
    # Assurez-vous d'avoir des données d'exemple pour Matiere dans create_db.py
    if classe_6eme_A:
        print(f"\nMatières de la {classe_6eme_A.nom_classe}:")
        matieres_6eme_A = classe_6eme_A.get_matieres()
        for matiere in matieres_6eme_A:
            print(f"- {matiere.discipline}")

    # Suppression de la classe de test
    print(f"\nSuppression de la classe '{nouvelle_classe.nom_classe}'...")
    nouvelle_classe.delete()
    classe_supprimee = Classe.get_by_id(nouvelle_classe.numero_classe)
    if classe_supprimee is None:
        print("Classe supprimée avec succès.")
    else:
        print("Échec de la suppression de la classe.")
    
    print("\n--- Fin du test de la classe Classe ---")