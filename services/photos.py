"""Gestion des fichiers photos des logements."""

import uuid
from pathlib import Path

# Dossier racine du projet (Liboso) : les chemins en base sont relatifs à ce dossier,
# par exemple "images/logement1_1.jpg".
DOSSIER_PROJET = Path(__file__).resolve().parent.parent
DOSSIER_IMAGES = DOSSIER_PROJET / "images"

EXTENSIONS_AUTORISEES = (".jpg", ".jpeg", ".png", ".webp")
TAILLE_MAX = 5 * 1024 * 1024      # 5 Mo par photo
NB_PHOTOS_MAX = 5                  # RG7


def lire_photo(chemin_fichier):
    """Retourne le contenu de la photo (bytes), ou None si le fichier n'existe pas."""
    chemin = DOSSIER_PROJET / chemin_fichier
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
    DOSSIER_IMAGES.mkdir(exist_ok=True)
    extension = Path(nom_fichier).suffix.lower()
    nouveau_nom = f"{uuid.uuid4().hex}{extension}"   # nom unique : pas d'écrasement
    (DOSSIER_IMAGES / nouveau_nom).write_bytes(contenu)
    return f"images/{nouveau_nom}"


def supprimer_fichier_photo(chemin_fichier):
    """Supprime le fichier d'une photo (s'il existe encore)."""
    chemin = DOSSIER_PROJET / chemin_fichier
    if chemin.is_file():
        chemin.unlink()