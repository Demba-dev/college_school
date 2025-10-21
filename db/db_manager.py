import sqlite3
import os
from .create_db import create_tables, add_sample_data

DB_NAME = "gestion_scolaire.db"
# Le chemin complet vers la base de données est maintenant relatif au dossier db
DB_PATH = os.path.join(os.path.dirname(__file__), DB_NAME)

def setup_db():
    """
    Initialise la base de données : crée les tables et ajoute les données d'exemple.
    """
    print(f"Vérification de la base de données : {DB_PATH}")
    create_tables()
    add_sample_data()
    print("Processus de configuration de la base de données terminé.")

def get_connection():
    """
    Crée et retourne une nouvelle connexion à la base de données SQLite.
    Assure que la connexion est fermée automatiquement par 'with' statement.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON")  # Activer la contrainte de clé étrangère
        conn.row_factory = sqlite3.Row  # Permet d'accéder aux colonnes par leur nom
        return conn
    except sqlite3.Error as e:
        print(f"Erreur de connexion à la base de données : {e}")
        return None

def execute_query(sql, params=(), commit=True):
    """
    Exécute une requête SQL (INSERT, UPDATE, DELETE).
    Retourne l'ID de la dernière ligne insérée si applicable, sinon None.
    """
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            if commit:
                conn.commit()
            if sql.strip().upper().startswith("INSERT"):
                return cursor.lastrowid
            return None # Pour UPDATE/DELETE ou autres qui ne retournent pas lastrowid
    except sqlite3.Error as e:
        print(f"Erreur lors de l'exécution de la requête '{sql}' avec params {params}: {e}")
        return None

def fetch_all(sql, params=()):
    """
    Exécute une requête SELECT et retourne tous les résultats.
    Les résultats sont des objets Row (dictionnaire-like).
    """
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"Erreur lors de la récupération des données '{sql}' avec params {params}: {e}")
        return []

def fetch_one(sql, params=()):
    """
    Exécute une requête SELECT et retourne le premier résultat.
    Le résultat est un objet Row (dictionnaire-like).
    """
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchone()
    except sqlite3.Error as e:
        print(f"Erreur lors de la récupération d'une seule donnée '{sql}' avec params {params}: {e}")
        return None

# --- Fonctions utilitaires de test (non utilisées dans l'application finale) ---
if __name__ == "__main__":
    # Petit test pour vérifier que db_manager fonctionne
    print("--- Test de db_manager ---")

    # Tester l'insertion
    print("\nInsertion d'une nouvelle ville (Testville)...")
    last_id = execute_query("INSERT INTO Ville (nom_ville, code_postal) VALUES (?, ?)", ('Testville', '99999'))
    if last_id:
        print(f"Ville insérée avec ID : {last_id}")
    else:
        print("Échec de l'insertion de la ville.")

    # Tester la récupération de toutes les villes
    print("\nRécupération de toutes les villes...")
    villes = fetch_all("SELECT * FROM Ville")
    for ville in villes:
        # Comme conn.row_factory = sqlite3.Row, on peut accéder par nom de colonne
        print(f"ID: {ville['code_ville']}, Nom: {ville['nom_ville']}, CP: {ville['code_postal']}")

    # Tester la récupération d'une seule ville
    print("\nRécupération d'une seule ville (Paris)...")
    paris = fetch_one("SELECT * FROM Ville WHERE nom_ville = ?", ('Paris',))
    if paris:
        print(f"Ville trouvée: ID: {paris['code_ville']}, Nom: {paris['nom_ville']}")
    else:
        print("Paris non trouvé.")
    
    # Tester la mise à jour
    print("\nMise à jour du code postal de Testville...")
    execute_query("UPDATE Ville SET code_postal = ? WHERE nom_ville = ?", ('88888', 'Testville'))
    testville_updated = fetch_one("SELECT * FROM Ville WHERE nom_ville = ?", ('Testville',))
    if testville_updated and testville_updated['code_postal'] == '88888':
        print("Code postal de Testville mis à jour avec succès.")
    else:
        print("Échec de la mise à jour de Testville.")
    
    # Tester la suppression
    print("\nSuppression de Testville...")
    execute_query("DELETE FROM Ville WHERE nom_ville = ?", ('Testville',))
    testville_deleted = fetch_one("SELECT * FROM Ville WHERE nom_ville = ?", ('Testville',))
    if not testville_deleted:
        print("Testville supprimée avec succès.")
    else:
        print("Échec de la suppression de Testville.")

    print("\n--- Fin du test de db_manager ---")
