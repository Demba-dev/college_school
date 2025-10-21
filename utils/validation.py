import re
from datetime import datetime

def validate_phone_number(phone_number):
    """
    Valide un numéro de téléphone.
    Accepte les formats courants (espaces, tirets, parenthèses).
    Exemples: 0123456789, 01 23 45 67 89, +33 1 23 45 67 89
    """
    if not phone_number:
        return True # Le champ peut être vide si non obligatoire

    # Supprime tous les caractères non numériques, sauf le signe '+' si au début
    cleaned_phone = re.sub(r'\D', '', phone_number)
    if phone_number.startswith('+'):
        cleaned_phone = '+' + cleaned_phone

    # Regex plus tolérant pour les numéros de téléphone internationaux et nationaux
    # Au moins 7 chiffres après un '+' ou 10 chiffres pour un numéro national
    if re.fullmatch(r'^\+\d{7,15}$', cleaned_phone) or re.fullmatch(r'^\d{10}$', cleaned_phone):
        return True
    return False

def is_valid_email(email):
    """
    Valide une adresse e-mail simple.
    """
    if not email:
        return True # Le champ peut être vide si non obligatoire

    # Regex basique pour une adresse email
    # user@domain.com
    if re.fullmatch(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return True
    return False

def is_positive_float(value_str):
    """
    Valide si une chaîne est un nombre décimal positif.
    """
    try:
        value = float(value_str)
        return value >= 0
    except ValueError:
        return False

def is_integer(value_str):
    """
    Valide si une chaîne est un entier.
    """
    try:
        int(value_str)
        return True
    except ValueError:
        return False

def is_valid_date(date_str, date_format="%Y-%m-%d"):
    """
    Valide si une chaîne est une date valide dans le format spécifié.
    Par défaut, le format est AAAA-MM-JJ.
    """
    if not date_str:
        return True # Le champ peut être vide si non obligatoire
    try:
        datetime.strptime(date_str, date_format)
        return True
    except ValueError:
        return False

# Ajoutez d'autres fonctions de validation ici au besoin
