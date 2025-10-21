import sqlite3
import os

DB_NAME = "gestion_scolaire.db"

def create_connection():
    """Crée et retourne une connexion à la base de données SQLite."""
    try:
        conn = sqlite3.connect(os.path.join(os.path.dirname(__file__), DB_NAME))
        return conn
    except sqlite3.Error as e:
        print(f"Erreur de connexion à la base de données : {e}")
        return None

def create_tables():
    """Crée toutes les tables nécessaires dans la base de données."""
    conn = create_connection()
    if conn:
        cursor = conn.cursor()
        try:
            # Table Ville
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Ville (
                    code_ville INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom_ville TEXT NOT NULL UNIQUE,
                    code_postal TEXT NOT NULL
                );
            """)

            # Table Famille
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Famille (
                    numero_famille INTEGER PRIMARY KEY AUTOINCREMENT,
                    prenom_responsable TEXT NOT NULL,
                    nom_responsable TEXT NOT NULL,
                    adresse TEXT,
                    code_ville INTEGER,
                    telephone TEXT,
                    FOREIGN KEY (code_ville) REFERENCES Ville(code_ville)
                );
            """)

            # Table Enseignant
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Enseignant (
                    numero_enseignant INTEGER PRIMARY KEY AUTOINCREMENT,
                    prenom_enseignant TEXT NOT NULL,
                    nom_enseignant TEXT NOT NULL,
                    adresse TEXT,
                    code_ville INTEGER,
                    telephone TEXT,
                    email TEXT UNIQUE,
                    FOREIGN KEY (code_ville) REFERENCES Ville(code_ville)
                );
            """)

            # Table Eleve
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Eleve (
                    numero_eleve INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_famille INTEGER NOT NULL,
                    nom_eleve TEXT NOT NULL,
                    prenom_eleve TEXT NOT NULL,
                    date_de_naissance TEXT, -- Format YYYY-MM-DD
                    FOREIGN KEY (numero_famille) REFERENCES Famille(numero_famille)
                );
            """)

            # Table Classe
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Classe (
                    numero_classe INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom_classe TEXT NOT NULL UNIQUE,
                    annee_scolaire TEXT, -- Ex: "2023-2024"
                    remarques_classe TEXT
                );
            """)

            # Table Matiere
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Matiere (
                    numero_matiere INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_classe INTEGER NOT NULL,
                    numero_enseignant INTEGER NOT NULL,
                    discipline TEXT NOT NULL,
                    FOREIGN KEY (numero_classe) REFERENCES Classe(numero_classe),
                    FOREIGN KEY (numero_enseignant) REFERENCES Enseignant(numero_enseignant)
                );
            """)

            # Table de liaison Classe_Eleve (pour relation N:N)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Classe_Eleve (
                    numero_classe INTEGER,
                    numero_eleve INTEGER,
                    PRIMARY KEY (numero_classe, numero_eleve),
                    FOREIGN KEY (numero_classe) REFERENCES Classe(numero_classe),
                    FOREIGN KEY (numero_eleve) REFERENCES Eleve(numero_eleve)
                );
            """)

            # Table Note
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Note (
                    numero_note INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_eleve INTEGER NOT NULL,
                    numero_matiere INTEGER NOT NULL,
                    note_valeur REAL NOT NULL, -- Utilisation de REAL pour les notes décimales
                    coefficient INTEGER NOT NULL DEFAULT 1,
                    remarques_note TEXT,
                    FOREIGN KEY (numero_eleve) REFERENCES Eleve(numero_eleve),
                    FOREIGN KEY (numero_matiere) REFERENCES Matiere(numero_matiere)
                );
            """)

            conn.commit()
            print("Toutes les tables ont été créées ou existent déjà.")

        except sqlite3.Error as e:
            print(f"Erreur lors de la création des tables : {e}")
        finally:
            conn.close()

def add_sample_data():
    """Ajoute des données d'exemple pour tester la base de données."""
    conn = create_connection()
    if conn:
        cursor = conn.cursor()
        try:
            # Ajout de données pour Ville
            cursor.execute("INSERT OR IGNORE INTO Ville (nom_ville, code_postal) VALUES ('Paris', '75001')")
            cursor.execute("INSERT OR IGNORE INTO Ville (nom_ville, code_postal) VALUES ('Lyon', '69001')")
            
            # Ajout de données pour Famille (nécessite l'ID de Ville)
            paris_id = cursor.execute("SELECT code_ville FROM Ville WHERE nom_ville='Paris'").fetchone()[0]
            lyon_id = cursor.execute("SELECT code_ville FROM Ville WHERE nom_ville='Lyon'").fetchone()[0]

            cursor.execute("INSERT OR IGNORE INTO Famille (numero_famille, prenom_responsable, nom_responsable, adresse, code_ville, telephone) VALUES (1, 'Jean', 'Dupont', '10 Rue de la Paix', ?, '0123456789')", (paris_id,))
            cursor.execute("INSERT OR IGNORE INTO Famille (numero_famille, prenom_responsable, nom_responsable, adresse, code_ville, telephone) VALUES (2, 'Marie', 'Martin', '25 Avenue des Roses', ?, '0987654321')", (lyon_id,))
            
            # Ajout de données pour Enseignant
            cursor.execute("INSERT OR IGNORE INTO Enseignant (numero_enseignant, prenom_enseignant, nom_enseignant, adresse, code_ville, telephone, email) VALUES (1, 'Pierre', 'Enseignant', '5 Av. du Savoir', ?, '0611223344', 'pierre.e@ecole.fr')", (paris_id,))
            cursor.execute("INSERT OR IGNORE INTO Enseignant (numero_enseignant, prenom_enseignant, nom_enseignant, adresse, code_ville, telephone, email) VALUES (2, 'Sophie', 'Pedagogue', '12 Rue des Maths', ?, '0755667788', 'sophie.p@ecole.fr')", (lyon_id,))

            # Ajout de données pour Eleve
            cursor.execute("INSERT OR IGNORE INTO Eleve (numero_eleve, numero_famille, nom_eleve, prenom_eleve, date_de_naissance) VALUES (1, 1, 'Dupont', 'Lucas', '2010-05-15')")
            cursor.execute("INSERT OR IGNORE INTO Eleve (numero_eleve, numero_famille, nom_eleve, prenom_eleve, date_de_naissance) VALUES (2, 1, 'Dupont', 'Emma', '2012-09-01')")
            cursor.execute("INSERT OR IGNORE INTO Eleve (numero_eleve, numero_famille, nom_eleve, prenom_eleve, date_de_naissance) VALUES (3, 2, 'Martin', 'Chloe', '2009-11-20')")

            # Ajout de données pour Classe
            cursor.execute("INSERT OR IGNORE INTO Classe (numero_classe, nom_classe, annee_scolaire, remarques_classe) VALUES (1, '6ème A', '2023-2024', 'Classe principale')")
            cursor.execute("INSERT OR IGNORE INTO Classe (numero_classe, nom_classe, annee_scolaire, remarques_classe) VALUES (2, '5ème B', '2023-2024', 'Classe avec options')")

            # Ajout de données pour Matiere
            cursor.execute("INSERT OR IGNORE INTO Matiere (numero_matiere, numero_classe, numero_enseignant, discipline) VALUES (1, 1, 1, 'Mathématiques')") # 6ème A par Pierre
            cursor.execute("INSERT OR IGNORE INTO Matiere (numero_matiere, numero_classe, numero_enseignant, discipline) VALUES (2, 1, 2, 'Français')") # 6ème A par Sophie
            cursor.execute("INSERT OR IGNORE INTO Matiere (numero_matiere, numero_classe, numero_enseignant, discipline) VALUES (3, 2, 1, 'Histoire-Géo')") # 5ème B par Pierre

            # Ajout de données pour Classe_Eleve
            cursor.execute("INSERT OR IGNORE INTO Classe_Eleve (numero_classe, numero_eleve) VALUES (1, 1)") # Lucas en 6ème A
            cursor.execute("INSERT OR IGNORE INTO Classe_Eleve (numero_classe, numero_eleve) VALUES (1, 2)") # Emma en 6ème A
            cursor.execute("INSERT OR IGNORE INTO Classe_Eleve (numero_classe, numero_eleve) VALUES (2, 3)") # Chloe en 5ème B

            # Ajout de données pour Note
            cursor.execute("INSERT OR IGNORE INTO Note (numero_note, numero_eleve, numero_matiere, note_valeur, coefficient, remarques_note) VALUES (1, 1, 1, 15.5, 2, 'Bon travail')") # Lucas, Maths
            cursor.execute("INSERT OR IGNORE INTO Note (numero_note, numero_eleve, numero_matiere, note_valeur, coefficient, remarques_note) VALUES (2, 1, 2, 12.0, 1, 'À améliorer')") # Lucas, Français
            cursor.execute("INSERT OR IGNORE INTO Note (numero_note, numero_eleve, numero_matiere, note_valeur, coefficient, remarques_note) VALUES (3, 3, 3, 18.0, 3, 'Excellent!')") # Chloe, Histoire-Géo

            conn.commit()
            print("Données d'exemple ajoutées ou existantes.")

        except sqlite3.Error as e:
            print(f"Erreur lors de l'insertion des données d'exemple : {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    print(f"Vérification de la base de données : {DB_NAME}")
    create_tables()
    add_sample_data()
    print("Processus de configuration de la base de données terminé.")