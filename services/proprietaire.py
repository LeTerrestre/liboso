"""Espace propriétaire : ses logements et les demandes reçues."""

from datetime import date

from services.db import get_connexion, periode_deja_reservee


def lister_logements_proprietaire(id_proprietaire):
    """Logements d'un propriétaire, avec le nombre de demandes en attente."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT l.id_logement, l.titre, l.loyer_mensuel, l.statut_annonce, v.nom_ville,
                   (SELECT COUNT(*) FROM demande AS d
                    WHERE d.id_logement = l.id_logement
                      AND d.statut_demande = 'en_attente') AS nb_en_attente
            FROM logement AS l
            JOIN ville AS v ON v.id_ville = l.id_ville
            WHERE l.id_utilisateur = ?
            ORDER BY l.date_creation DESC, l.id_logement DESC
            """,
            (id_proprietaire,),
        ).fetchall()
    finally:
        connexion.close()


def lister_demandes_recues(id_proprietaire):
    """Demandes reçues sur les logements du propriétaire (en attente d'abord)."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT d.id_demande, d.date_entree, d.date_sortie, d.nb_mois, d.message,
                   d.statut_demande, l.titre, u.prenom, u.nom, u.email
            FROM demande AS d
            JOIN logement AS l ON l.id_logement = d.id_logement
            JOIN utilisateur AS u ON u.id_utilisateur = d.id_utilisateur
            WHERE l.id_utilisateur = ?
              AND d.statut_demande != 'annulee'
            ORDER BY d.statut_demande != 'en_attente', d.date_demande DESC
            """,
            (id_proprietaire,),
        ).fetchall()
    finally:
        connexion.close()


def repondre_demande(id_demande, id_proprietaire, accepter):
    """
    Accepte ou refuse une demande en attente.
    RG16 : accepter refuse automatiquement les autres demandes en attente
    sur le même logement dont les dates se chevauchent.
    Tout se fait dans une seule transaction : soit tout réussit, soit rien ne change.
    """
    connexion = get_connexion()
    try:
        with connexion:   # transaction : commit si tout va bien, rollback en cas d'erreur
            demande = connexion.execute(
                """
                SELECT d.id_logement, d.date_entree, d.date_sortie
                FROM demande AS d
                JOIN logement AS l ON l.id_logement = d.id_logement
                WHERE d.id_demande = ? AND l.id_utilisateur = ?
                  AND d.statut_demande = 'en_attente'
                """,
                (id_demande, id_proprietaire),
            ).fetchone()
            if demande is None:
                raise ValueError("Cette demande n'est plus en attente.")

            # On ne peut pas accepter si le logement est déjà réservé sur ces dates
            if accepter and periode_deja_reservee(connexion, demande["id_logement"],
                                                  demande["date_entree"], demande["date_sortie"]):
                raise ValueError("Ce logement est déjà réservé sur une partie de cette période.")

            aujourd_hui = date.today().isoformat()
            nouveau_statut = "acceptee" if accepter else "refusee"
            connexion.execute(
                "UPDATE demande SET statut_demande = ?, date_reponse = ? WHERE id_demande = ?",
                (nouveau_statut, aujourd_hui, id_demande),
            )

            if accepter:
                # Deux périodes se chevauchent si l'une commence avant la fin de l'autre
                connexion.execute(
                    """
                    UPDATE demande
                    SET statut_demande = 'refusee', date_reponse = ?
                    WHERE id_logement = ? AND id_demande != ?
                      AND statut_demande = 'en_attente'
                      AND date_entree < ? AND date_sortie > ?
                    """,
                    (aujourd_hui, demande["id_logement"], id_demande,
                     demande["date_sortie"], demande["date_entree"]),
                )
    finally:
        connexion.close()