"""Gestion des fichiers photos des logements."""

from pathlib import Path

# Dossier racine du projet (Liboso) : les chemins en base sont relatifs à ce dossier,
# par exemple "images/logement1_1.jpg".
DOSSIER_PROJET = Path(__file__).resolve().parent.parent


def lire_photo(chemin_fichier):
    """Retourne le contenu de la photo (bytes), ou None si le fichier n'existe pas."""
    chemin = DOSSIER_PROJET / chemin_fichier
    if chemin.is_file():
        return chemin.read_bytes()
    return None