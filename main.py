from views.main_view import MainView
from db.db_manager import setup_db # Importer la fonction de setup DB


if __name__ == "__main__":
    # Assurez-vous que la base de données est prête
    # (Création des tables et insertion des données d'exemple)
    # C'est un peu un hack pour le moment, idéalement on ferait un check
    # Mais pour l'initialisation, c'est suffisant.
    # Appeler directement create_db.py si vous n'avez pas encore de db_manager.setup_db
    # ou si vous voulez être sûr qu'elle est créée.
    # Pour l'instant, nous allons simuler un appel à une fonction dans db_manager
    # qui ferait le travail de create_db.py.
    # TODO: Refactorer create_db.py pour être une fonction appelée ici
    
    # Pour le moment, nous allons simplement nous assurer que la base de données est créée
    # en appelant directement le script create_db.py. Dans une vraie application,
    # vous l'intégreriez mieux via db_manager ou un script d'installation.
    try:
        import subprocess
        subprocess.run(["python", "db/create_db.py"], check=True)
        print("Base de données vérifiée/initialisée.")
    except Exception as e:
        print(f"Erreur lors de l'initialisation de la base de données : {e}")
        # Gérer l'erreur, peut-être ne pas lancer l'application

    app = MainView()
    app.mainloop()