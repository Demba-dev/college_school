# views/bulletin/event_handler.py
"""
Module pour la gestion des événements de la frame des bulletins.
"""

from tkinter import messagebox, filedialog
from models.bulletin_note import BulletinNote

class BulletinEventHandler:
    """Classe pour gérer les événements de BulletinFrame."""
    
    def __init__(self, frame):
        """
        Initialise le gestionnaire d'événements.
        
        Args:
            frame: L'instance de BulletinFrame.
        """
        self.frame = frame

    def on_eleve_selected(self, event):
        """Appelé quand un élève est sélectionné dans la combobox."""
        selected = self.frame.eleve_var.get()
        if selected:
            try:
                eleve_id = int(selected.split("ID: ")[1].strip(")"))
                self.frame.display_handler.display_bulletin(eleve_id)
            except (IndexError, ValueError):
                messagebox.showerror("Erreur", "Format d'élève invalide. Veuillez sélectionner un élève valide.")
                self.frame.eleve_combo.set('')

    def generate_bulletin_pdf(self):
        """Génère un PDF du bulletin pour l'élève sélectionné."""
        selected = self.frame.eleve_var.get()
        if not selected:
            messagebox.showwarning("Avertissement", "Veuillez sélectionner un élève avant de générer le PDF.")
            return
        
        try:
            eleve_id = int(selected.split("ID: ")[1].strip(")"))
            save_path = filedialog.asksaveasfilename(defaultextension=".pdf", 
                                                     filetypes=[("Fichiers PDF", "*.pdf")], 
                                                     title="Enregistrer le bulletin PDF")
            if not save_path:
                return
            
            bulletin = BulletinNote(eleve_id)
            bulletin.generate_pdf(save_path)
            
            messagebox.showinfo("Succès", f"Le bulletin a été généré avec succès:\n{save_path}")
        
        except (IndexError, ValueError):
            messagebox.showerror("Erreur", "Format d'élève invalide. Veuillez sélectionner un élève valide.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la génération du PDF: {str(e)}")
