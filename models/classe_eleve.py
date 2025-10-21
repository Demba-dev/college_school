import sys
import os

# Ajoute le répertoire parent au chemin de recherche pour les imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db import db_manager

class ClasseEleve:
    TABLE_NAME = "Classe_Eleve"

    def __init__(self, numero_classe, numero_eleve):
        self.numero_classe = numero_classe
        self.numero_eleve = numero_eleve

    def save(self):
        """
        Inscrit un élève dans une classe.
        Retourne True si l'insertion est réussie, False sinon.
        """
        sql = f"INSERT INTO {self.TABLE_NAME} (numero_classe, numero_eleve) VALUES (?, ?)"
        result = db_manager.execute_query(sql, (self.numero_classe, self.numero_eleve))
        return result is not None # lastrowid ne fonctionne pas pour les tables de liaison sans PK autoinc

    def delete(self):
        """
        Désinscrit un élève d'une classe.
        Retourne True si la suppression est réussie, False sinon.
        """
        sql = f"DELETE FROM {self.TABLE_NAME} WHERE numero_classe = ? AND numero_eleve = ?"
        db_manager.execute_query(sql, (self.numero_classe, self.numero_eleve))
        # Vérifier si la suppression a eu lieu (en tentant de récupérer l'élément)
        check_sql = f"SELECT COUNT(*) as count FROM {self.TABLE_NAME} WHERE numero_classe = ? AND numero_eleve = ?"
        result = db_manager.fetch_one(check_sql, (self.numero_classe, self.numero_eleve))
        # Vérifier si le résultat est None avant d'accéder à l'index
        if result is None:
            return False
        return result['count'] == 0 # Si le count est 0, l'élément a bien été supprimé

    @classmethod
    def get_eleves_by_classe(cls, numero_classe, annee_scolaire=None):
        """
        Récupère tous les élèves inscrits à une classe donnée.
        Si annee_scolaire est fournie, filtre les élèves inscrits dans une classe de cette année.
        Retourne une liste d'objets Eleve.
        """
        from models.eleve import Eleve
        from models.classe import Classe

        params = [numero_classe]
        
        # Requête de base pour joindre Eleve et Classe_Eleve
        sql = f"""
            SELECT e.* 
            FROM Eleve e 
            JOIN {cls.TABLE_NAME} ce ON e.numero_eleve = ce.numero_eleve
        """
        
        # Si une année scolaire est spécifiée, on ajoute une jointure sur Classe
        if annee_scolaire:
            sql += " JOIN Classe c ON ce.numero_classe = c.numero_classe"
            sql += " WHERE ce.numero_classe = ? AND c.annee_scolaire = ?"
            params.append(annee_scolaire)
        else:
            sql += " WHERE ce.numero_classe = ?"

        rows = db_manager.fetch_all(sql, tuple(params))
        
        eleves = []
        for row in rows:
            eleve = Eleve(
                numero_famille=row['numero_famille'],
                nom_eleve=row['nom_eleve'],
                prenom_eleve=row['prenom_eleve'],
                date_de_naissance=row['date_de_naissance'],
                numero_eleve=row['numero_eleve']
            )
            eleves.append(eleve)
        return eleves

    @classmethod
    def get_classes_by_eleve(cls, numero_eleve):
        """
        Récupère toutes les classes auxquelles un élève est inscrit.
        Retourne une liste d'objets Classe.
        """
        from models.classe import Classe # Importation locale
        sql = f"SELECT c.* FROM Classe c JOIN {cls.TABLE_NAME} ce ON c.numero_classe = ce.numero_classe WHERE ce.numero_eleve = ?"
        rows = db_manager.fetch_all(sql, (numero_eleve,))
        
        # Créer les objets Classe avec les paramètres nommés explicites
        classes = []
        for row in rows:
            classe = Classe(
                nom_classe=row['nom_classe'],
                annee_scolaire=row['annee_scolaire'],
                remarques_classe=row['remarques_classe'],
                numero_classe=row['numero_classe']
            )
            classes.append(classe)
        return classes

    @classmethod
    def is_eleve_in_classe(cls, numero_classe, numero_eleve):
        """
        Vérifie si un élève est inscrit à une classe.
        """
        sql = f"SELECT 1 FROM {cls.TABLE_NAME} WHERE numero_classe = ? AND numero_eleve = ?"
        return db_manager.fetch_one(sql, (numero_classe, numero_eleve)) is not None

# --- Bloc de test pour le modèle ClasseEleve ---
if __name__ == "__main__":
    print("\n**** Début du test du modèle ClasseEleve ****")

    # Assurez-vous d'avoir des données d'exemple avec classe 1 (6ème A), élève 1 (Lucas), élève 2 (Emma)
    # Vérification initiale
    print("Vérification : Lucas (ID 1) est-il en 6ème A (ID 1) ?")
    print(f"Réponse : {ClasseEleve.is_eleve_in_classe(1, 1)}") # Devrait être True

    print("\nVérification : Emma (ID 2) est-elle en 6ème A (ID 1) ?")
    print(f"Réponse : {ClasseEleve.is_eleve_in_classe(1, 2)}") # Devrait être True

    # Ajout d'une nouvelle inscription (ex: Chloe (ID 3) en 6ème A (ID 1))
    print("\nInscription de Chloe (ID 3) en 6ème A (ID 1)...")
    nouvelle_inscription = ClasseEleve(numero_classe=1, numero_eleve=3)
    if nouvelle_inscription.save():
        print("Chloe inscrite en 6ème A avec succès.")
    else:
        print("Échec de l'inscription de Chloe en 6ème A (peut-être déjà inscrite).")
    
    print("Vérification : Chloe (ID 3) est-elle en 6ème A (ID 1) ?")
    print(f"Réponse : {ClasseEleve.is_eleve_in_classe(1, 3)}") # Devrait être True

    # Récupération des élèves d'une classe
    print("\nRécupération des élèves de la classe 6ème A (ID 1):")
    eleves_6eme_a = ClasseEleve.get_eleves_by_classe(1)
    for eleve in eleves_6eme_a:
        print(f" - {eleve.prenom_eleve} {eleve.nom_eleve} (ID: {eleve.numero_eleve})")

    # Récupération des classes d'un élève
    print("\nRécupération des classes de Lucas Dupont (ID 1):")
    classes_lucas = ClasseEleve.get_classes_by_eleve(1)
    for classe in classes_lucas:
        print(f" - {classe.nom_classe} (ID: {classe.numero_classe})")

    # Désinscription d'un élève d'une classe (ex: Chloe (ID 3) de 6ème A (ID 1))
    print("\nDésinscription de Chloe (ID 3) de 6ème A (ID 1)...")
    inscription_a_supprimer = ClasseEleve(numero_classe=1, numero_eleve=3)
    if inscription_a_supprimer.delete():
        print("Chloe désinscrite de 6ème A avec succès.")
    else:
        print("Échec de la désinscription de Chloe de 6ème A.")
    
    print("Vérification : Chloe (ID 3) est-elle toujours en 6ème A (ID 1) ?")
    print(f"Réponse : {ClasseEleve.is_eleve_in_classe(1, 3)}") # Devrait être False

    print("\n**** Fin du test du modèle ClasseEleve ****")
