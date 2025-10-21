# models/bulletin_note.py
from db import db_manager
from models.eleve import Eleve
from models.famille import Famille
from models.ville import Ville
from models.classe import Classe
from models.matiere import Matiere
from models.enseignant import Enseignant
from models.note import Note

# Imports pour la génération de PDF
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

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
        
        self._load_data()
        
    def _load_data(self):
        """Charge toutes les données nécessaires pour le bulletin"""
        self.eleve = Eleve.get_by_id(self.numero_eleve)
        if not self.eleve:
            raise ValueError(f"Élève avec ID {self.numero_eleve} non trouvé")
            
        self.famille = self.eleve.get_famille()
        if self.famille and self.famille.code_ville:
            self.ville = Ville.get_by_id(self.famille.code_ville)
            
        classes = self.eleve.get_classes_inscrits()
        if classes:
            classes.sort(key=lambda c: c.annee_scolaire, reverse=True)
            self.classe = classes[0]
            
            self.matieres = self.classe.get_matieres()
            
            for matiere in self.matieres:
                notes = Note.get_notes_by_eleve_and_matiere(self.numero_eleve, matiere.numero_matiere)
                self.notes_par_matiere[matiere.numero_matiere] = notes
                
                moyenne, coef = Note.calculate_average_by_eleve_and_matiere(
                    self.numero_eleve, matiere.numero_matiere
                )
                self.moyennes_par_matiere[matiere.numero_matiere] = {
                    'moyenne': moyenne,
                    'coefficient': coef
                }
            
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
        """Génère un PDF du bulletin de notes en utilisant ReportLab."""
        data = self.get_bulletin_data()
        if not data:
            raise ValueError("Aucune donnée de bulletin à générer.")

        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Titre
        story.append(Paragraph("Bulletin de Notes", styles['h1']))
        story.append(Spacer(1, 0.2*inch))

        # Informations sur l'élève
        info_text = f"""
            <b>Élève:</b> {data['eleve']['prenom']} {data['eleve']['nom']}<br/>
            <b>Classe:</b> {data['classe']['nom']}<br/>
            <b>Année Scolaire:</b> {data['classe']['annee_scolaire']}
        """
        story.append(Paragraph(info_text, styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        # Tableau des notes
        styles = getSampleStyleSheet()
        style_body = styles['Normal']
        style_header = ParagraphStyle(name='Header', parent=styles['Normal'], fontName='Helvetica-Bold', alignment=1)

        header = [Paragraph(cell, style_header) for cell in ["Matière", "Enseignant", "Moyenne", "Coefficient", "Appréciation"]]
        table_data = [header]

        for matiere in data['matieres']:
            moyenne = f"{matiere['moyenne']:.2f}" if matiere['moyenne'] is not None else "N/A"
            appreciation = "Null"
            if matiere['moyenne'] is not None:
                if matiere['moyenne'] < 10: appreciation = "Efforts à poursuivre"
                elif 10 <= matiere['moyenne'] < 12: appreciation = "Passable"
                elif 12 <= matiere['moyenne'] < 13: appreciation = "Assez bien"
                elif 13 <= matiere['moyenne'] < 14: appreciation = "Bien"
                elif 14 <= matiere['moyenne'] < 16: appreciation = "Bon travail"
                elif matiere['moyenne'] >= 16: appreciation = "Excellent"

            row = [
                Paragraph(matiere['nom'], style_body),
                Paragraph(matiere.get('enseignant', 'N/A'), style_body),
                Paragraph(moyenne, style_body),
                Paragraph(str(matiere.get('coefficient_total', 'N/A')), style_body),
                Paragraph(appreciation, style_body)
            ]
            table_data.append(row)

        table = Table(table_data, colWidths=[1.5*inch, 1.5*inch, 1*inch, 1*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
        story.append(Spacer(1, 0.3*inch))

        # Résumé
        moyenne_gen = data['moyenne_generale']
        if moyenne_gen is not None:
            summary_text = f"<b>Moyenne Générale: {moyenne_gen:.2f} / 20</b>"
            story.append(Paragraph(summary_text, styles['h3']))

        doc.build(story)
