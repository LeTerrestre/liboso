"""Accès à la base de données SQLite de Liboso."""

import sqlite3
from pathlib import Path

# Chemin du fichier liboso.db, calculé à partir de l'emplacement de ce fichier.
# Ainsi, le chemin est juste quel que soit le dossier d'où on lance l'appli.
CHEMIN_BD = Path(__file__).resolve().parent.parent / "base_de_donnees" / "liboso.db"


def get_connexion():
    """Ouvre une connexion à la base et active les clés étrangères."""
    connexion = sqlite3.connect(CHEMIN_BD)
    connexion.row_factory = sqlite3.Row      # accès aux colonnes par leur nom
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion


def lister_logements_publies():
    """Retourne les logements visibles dans la recherche (RG8)."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT l.id_logement, l.titre, l.type_logement, l.loyer_mensuel,
                   v.nom_ville
            FROM logement AS l
            JOIN ville AS v ON v.id_ville = l.id_ville
            WHERE l.statut_annonce = 'publiee'
            ORDER BY l.loyer_mensuel
            """
        ).fetchall()
    finally:
        connexion.close()


# Petit test : ce bloc ne s'exécute que si on lance ce fichier directement.
if __name__ == "__main__":
    for logement in lister_logements_publies():
        print(logement["titre"], "-", logement["nom_ville"], "-", logement["loyer_mensuel"], "EUR")