"""Espace administrateur : validation des annonces, photos, utilisateurs."""

from services.db import get_connexion
from services.photos import supprimer_fichier_photo


def lister_annonces_a_valider():
    """Annonces en attente de validation (RG8), les plus anciennes d'abord."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT l.id_logement, l.titre, l.type_logement, l.loyer_mensuel,
                   l.date_creation, v.nom_ville, u.prenom, u.nom
            FROM logement AS l
            JOIN ville AS v ON v.id_ville = l.id_ville
            JOIN utilisateur AS u ON u.id_utilisateur = l.id_utilisateur
            WHERE l.statut_annonce = 'en_attente'
            ORDER BY l.date_creation, l.id_logement
            """
        ).fetchall()
    finally:
        connexion.close()


def decider_annonce(id_logement, publier):
    """Publie ou rejette une annonce en attente."""
    nouveau_statut = "publiee" if publier else "rejetee"
    connexion = get_connexion()
    try:
        curseur = connexion.execute(
            "UPDATE logement SET statut_annonce = ? "
            "WHERE id_logement = ? AND statut_annonce = 'en_attente'",
            (nouveau_statut, id_logement),
        )
        connexion.commit()
        if curseur.rowcount == 0:
            raise ValueError("Cette annonce a déjà été traitée.")
    finally:
        connexion.close()


def supprimer_photo(id_photo):
    """
    Supprime une photo (ligne en base + fichier),
    puis renumérote les photos restantes : 1, 2, 3...
    """
    connexion = get_connexion()
    try:
        with connexion:   # transaction
            photo = connexion.execute(
                "SELECT chemin_fichier, id_logement FROM photo WHERE id_photo = ?",
                (id_photo,),
            ).fetchone()
            if photo is None:
                raise ValueError("Cette photo n'existe plus.")
            connexion.execute("DELETE FROM photo WHERE id_photo = ?", (id_photo,))

            restantes = connexion.execute(
                "SELECT id_photo FROM photo WHERE id_logement = ? ORDER BY ordre",
                (photo["id_logement"],),
            ).fetchall()
            for nouvel_ordre, ligne in enumerate(restantes, start=1):
                connexion.execute("UPDATE photo SET ordre = ? WHERE id_photo = ?",
                                  (nouvel_ordre, ligne["id_photo"]))
    finally:
        connexion.close()
    # Le fichier n'est effacé qu'une fois la base mise à jour
    supprimer_fichier_photo(photo["chemin_fichier"])


def lister_utilisateurs():
    """Tous les comptes sauf les administrateurs."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT id_utilisateur, prenom, nom, email, role, est_bloque
            FROM utilisateur
            WHERE role != 'admin'
            ORDER BY nom, prenom
            """
        ).fetchall()
    finally:
        connexion.close()


def changer_blocage(id_utilisateur, bloquer):
    """Bloque ou débloque un compte (un compte bloqué ne peut plus se connecter)."""
    connexion = get_connexion()
    try:
        curseur = connexion.execute(
            "UPDATE utilisateur SET est_bloque = ? "
            "WHERE id_utilisateur = ? AND role != 'admin'",
            (1 if bloquer else 0, id_utilisateur),
        )
        connexion.commit()
        if curseur.rowcount == 0:
            raise ValueError("Ce compte ne peut pas être modifié.")
    finally:
        connexion.close()