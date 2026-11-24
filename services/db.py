"""Accès à la base de données SQLite de Liboso."""

import os
import shutil
import sqlite3
from pathlib import Path

DOSSIER_PROJET = Path(__file__).resolve().parent.parent
BD_INITIALE = DOSSIER_PROJET / "base_de_donnees" / "liboso.db"

# Dans l'application installée (téléphone), Flet donne un dossier où l'appli
# a le droit d'écrire : FLET_APP_STORAGE_DATA. Sur le PC (python main.py),
# cette variable n'existe pas et on garde la base du dossier du projet.
if os.environ.get("FLET_APP_STORAGE_DATA"):
    DOSSIER_DONNEES = Path(os.environ["FLET_APP_STORAGE_DATA"])
    CHEMIN_BD = DOSSIER_DONNEES / "liboso.db"
    if not CHEMIN_BD.exists():
        # Premier lancement : on copie la base livrée avec l'application
        DOSSIER_DONNEES.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BD_INITIALE, CHEMIN_BD)
else:
    DOSSIER_DONNEES = DOSSIER_PROJET
    CHEMIN_BD = BD_INITIALE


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


def get_logement(id_logement):
    """Retourne toutes les infos d'un logement, avec sa ville, son pays et son propriétaire."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT l.*, v.nom_ville, v.code_postal, p.nom_pays,
                   u.prenom AS prenom_proprietaire
            FROM logement AS l
            JOIN ville AS v ON v.id_ville = l.id_ville
            JOIN pays AS p ON p.id_pays = v.id_pays
            JOIN utilisateur AS u ON u.id_utilisateur = l.id_utilisateur
            WHERE l.id_logement = ?
            """,
            (id_logement,),
        ).fetchone()
    finally:
        connexion.close()


def lister_photos(id_logement):
    """Retourne les photos d'un logement, dans l'ordre d'affichage."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            "SELECT id_photo, chemin_fichier, ordre FROM photo "
            "WHERE id_logement = ? ORDER BY ordre",
            (id_logement,),
        ).fetchall()
    finally:
        connexion.close()


def lister_durees_acceptees(id_logement):
    """Retourne la liste des durées (en mois) acceptées par un logement."""
    connexion = get_connexion()
    try:
        lignes = connexion.execute(
            "SELECT nb_mois FROM accepter WHERE id_logement = ? ORDER BY nb_mois",
            (id_logement,),
        ).fetchall()
        return [ligne["nb_mois"] for ligne in lignes]
    finally:
        connexion.close()


def periode_deja_reservee(connexion, id_logement, date_entree, date_sortie):
    """
    True si une demande ACCEPTÉE du logement chevauche la période donnée.
    Deux périodes se chevauchent si l'une commence avant la fin de l'autre.
    """
    ligne = connexion.execute(
        """
        SELECT 1 FROM demande
        WHERE id_logement = ? AND statut_demande = 'acceptee'
          AND date_entree < ? AND date_sortie > ?
        """,
        (id_logement, date_sortie, date_entree),
    ).fetchone()
    return ligne is not None


# Petit test : python -m services.db
if __name__ == "__main__":
    print("Tous :", len(rechercher_logements()))
    print("12 mois :", [l["titre"] for l in rechercher_logements(nb_mois=12)])
    print("Max 700 EUR :", [l["titre"] for l in rechercher_logements(loyer_max=700)])