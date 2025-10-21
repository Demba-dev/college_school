# models/bulletin_note.py
from db import db_manager
from models.eleve import Eleve
from models.famille import Famille
from models.ville import Ville
from models.classe import Classe
from models.matiere import Matiere
from models.enseignant import Enseignant
from models.note import Note

class BulletinNote:
    def __init__(self, numero_eleve):
        self.numero_eleve = numero_eleve
        self.eleve = None
        self.famille = None
        self.ville = None
        self.classe = None
        self.matieres = []
        self.notes_par_matiere = {}
        self.moyennes_par_matiere = {}
        self.moyenne_generale = None
        self.total_coefficients = 0
        
        # Charger toutes les données
        self._load_data()
        
    def _load_data(self):
        """Charge toutes les données nécessaires pour le bulletin"""
        # Charger l'élève
        self.eleve = Eleve.get_by_id(self.numero_eleve)
        if not self.eleve:
            raise ValueError(f"Élève avec ID {self.numero_eleve} non trouvé")
            
        # Charger la famille et la ville
        self.famille = self.eleve.get_famille()
        if self.famille and self.famille.code_ville:
            self.ville = Ville.get_by_id(self.famille.code_ville)
            
        # Charger la classe (on prend la première si l'élève est dans plusieurs classes)
        classes = self.eleve.get_classes_inscrits()
        if classes:
            self.classe = classes[0]
            
            # Charger les matières de la classe
            self.matieres = self.classe.get_matieres()
            
            # Charger les notes pour chaque matière
            for matiere in self.matieres:
                notes = Note.get_notes_by_eleve_and_matiere(self.numero_eleve, matiere.numero_matiere)
                self.notes_par_matiere[matiere.numero_matiere] = notes
                
                # Calculer la moyenne pour cette matière
                moyenne, coef = Note.calculate_average_by_eleve_and_matiere(
                    self.numero_eleve, matiere.numero_matiere
                )
                self.moyennes_par_matiere[matiere.numero_matiere] = {
                    'moyenne': moyenne,
                    'coefficient': coef
                }
            
            # Calculer la moyenne générale
            self.moyenne_generale, self.total_coefficients = Note.calculate_average_by_eleve(self.numero_eleve)
    
    def get_bulletin_data(self):
        """Retourne toutes les données formatées pour le bulletin"""
        if not self.eleve or not self.classe:
            return None
            
        bulletin_data = {
            'eleve': {
                'id': self.eleve.numero_eleve,
                'nom': self.eleve.nom_eleve,
                'prenom': self.eleve.prenom_eleve,
                'date_naissance': self.eleve.date_de_naissance
            },
            'famille': {
                'nom_responsable': self.famille.nom_responsable if self.famille else "",
                'prenom_responsable': self.famille.prenom_responsable if self.famille else "",
                'adresse': self.famille.adresse if self.famille else "",
                'telephone': self.famille.telephone if self.famille else ""
            },
            'ville': {
                'nom': self.ville.nom_ville if self.ville else "",
                'code_postal': self.ville.code_postal if self.ville else ""
            },
            'classe': {
                'nom': self.classe.nom_classe,
                'annee_scolaire': self.classe.annee_scolaire
            },
            'matieres': [],
            'moyenne_generale': self.moyenne_generale
        }
        
        # Ajouter les données pour chaque matière
        for matiere in self.matieres:
            enseignant = matiere.get_enseignant()
            notes = self.notes_par_matiere.get(matiere.numero_matiere, [])
            moyenne_info = self.moyennes_par_matiere.get(matiere.numero_matiere, {'moyenne': None, 'coefficient': 0})
            
            matiere_data = {
                'nom': matiere.discipline,
                'enseignant': f"{enseignant.prenom_enseignant} {enseignant.nom_enseignant}" if enseignant else "",
                'notes': [{'valeur': note.note_valeur, 'coefficient': note.coefficient, 'remarque': note.remarques_note} for note in notes],
                'moyenne': moyenne_info['moyenne'],
                'coefficient_total': moyenne_info['coefficient']
            }
            
            bulletin_data['matieres'].append(matiere_data)
            
        return bulletin_data
    
    def generate_pdf(self, output_path):
        """Génère un PDF du bulletin de notes"""
        # Cette méthode nécessiterait une bibliothèque comme ReportLab ou FPDF
        # pour générer un PDF à partir des données du bulletin
        pass
