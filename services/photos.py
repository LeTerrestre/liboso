"""Gestion des fichiers photos des logements."""

import uuid
from pathlib import Path

from services.db import DOSSIER_DONNEES, DOSSIER_PROJET

# Les chemins en base sont relatifs, par exemple "images/logement1_1.jpg".
# - les photos d'exemple sont livrées avec l'appli (DOSSIER_PROJET) ;
# - les nouvelles photos sont écrites là où l'appli peut écrire (DOSSIER_DONNEES).
DOSSIER_IMAGES = DOSSIER_DONNEES / "images"

EXTENSIONS_AUTORISEES = (".jpg", ".jpeg", ".png", ".webp")
TAILLE_MAX = 5 * 1024 * 1024      # 5 Mo par photo
NB_PHOTOS_MAX = 5                  # RG7


def lire_photo(chemin_fichier):
    """Retourne le contenu de la photo (bytes), ou None si le fichier n'existe pas."""
    for dossier in (DOSSIER_DONNEES, DOSSIER_PROJET):
        chemin = dossier / chemin_fichier
        if chemin.is_file():
            return chemin.read_bytes()
    return None


def verifier_photo(nom_fichier, contenu):
    """Lève une ValueError si la photo n'a pas le bon format ou est trop lourde."""
    if Path(nom_fichier).suffix.lower() not in EXTENSIONS_AUTORISEES:
        raise ValueError(f"{nom_fichier} : seuls les formats JPG, PNG et WEBP sont acceptés.")
    if len(contenu) > TAILLE_MAX:
        raise ValueError(f"{nom_fichier} : la photo dépasse 5 Mo.")


def enregistrer_photo(nom_fichier, contenu):
    """
    Copie la photo dans le dossier images/ sous un nom unique
    et retourne le chemin relatif à stocker en base.
    """
    DOSSIER_IMAGES.mkdir(parents=True, exist_ok=True)
    extension = Path(nom_fichier).suffix.lower()
    nouveau_nom = f"{uuid.uuid4().hex}{extension}"   # nom unique : pas d'écrasement
    (DOSSIER_IMAGES / nouveau_nom).write_bytes(contenu)
    return f"images/{nouveau_nom}"


def supprimer_fichier_photo(chemin_fichier):
    """Supprime le fichier d'une photo (s'il existe encore et si on a le droit)."""
    for dossier in (DOSSIER_DONNEES, DOSSIER_PROJET):
        chemin = dossier / chemin_fichier
        try:
            if chemin.is_file():
                chemin.unlink()
                return
        except OSError:
            pass   # fichier livré avec l'appli : lecture seule sur le téléphone