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


def lister_villes():
    """Retourne toutes les villes, triées par nom (pour la liste déroulante)."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            "SELECT id_ville, nom_ville FROM ville ORDER BY nom_ville"
        ).fetchall()
    finally:
        connexion.close()


def rechercher_logements(id_ville=None, nb_mois=None, loyer_max=None):
    """
    Retourne les logements publiés (RG8) qui correspondent aux critères.
    Un critère à None est ignoré.
    """
    requete = """
        SELECT DISTINCT l.id_logement, l.titre, l.type_logement, l.loyer_mensuel,
                        v.nom_ville
        FROM logement AS l
        JOIN ville AS v ON v.id_ville = l.id_ville
        LEFT JOIN accepter AS a ON a.id_logement = l.id_logement
        WHERE l.statut_annonce = 'publiee'
    """
    parametres = []

    # On ajoute une condition seulement si le critère est rempli
    if id_ville is not None:
        requete += " AND l.id_ville = ?"
        parametres.append(id_ville)
    if nb_mois is not None:
        requete += " AND a.nb_mois = ?"
        parametres.append(nb_mois)
    if loyer_max is not None:
        requete += " AND l.loyer_mensuel <= ?"
        parametres.append(loyer_max)

    requete += " ORDER BY l.loyer_mensuel"

    connexion = get_connexion()
    try:
        return connexion.execute(requete, parametres).fetchall()
    finally:
        connexion.close()


# Petit test : python -m services.db
if __name__ == "__main__":
    print("Tous :", len(rechercher_logements()))
    print("12 mois :", [l["titre"] for l in rechercher_logements(nb_mois=12)])
    print("Max 700 EUR :", [l["titre"] for l in rechercher_logements(loyer_max=700)])