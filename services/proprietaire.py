"""Espace propriétaire : ses logements et les demandes reçues."""

from datetime import date

from services.db import get_connexion, periode_deja_reservee
from services.demandes import lire_date
from services.photos import (
    NB_PHOTOS_MAX,
    enregistrer_photo,
    supprimer_fichier_photo,
    verifier_photo,
)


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
            # BEGIN IMMEDIATE : on verrouille la base en écriture AVANT de lire.
            # Deux acceptations lancées en même temps passent donc l'une après l'autre.
            connexion.execute("BEGIN IMMEDIATE")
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


def creer_logement(id_proprietaire, titre, type_logement, adresse, id_ville,
                   surface, loyer, est_meuble, texte_date_dispo, description,
                   durees, photos):
    """
    Crée un logement avec ses durées acceptées et ses photos.
    `photos` est une liste de (nom_fichier, contenu_en_bytes).
    L'annonce est créée « en_attente » : elle doit être validée par l'admin (RG8).
    """
    # --- Vérifications ---
    titre = (titre or "").strip()
    adresse = (adresse or "").strip()
    if not titre or not adresse:
        raise ValueError("Le titre et l'adresse sont obligatoires.")
    if len(titre) > 100:
        raise ValueError("Le titre ne peut pas dépasser 100 caractères.")
    if len(adresse) > 150:
        raise ValueError("L'adresse ne peut pas dépasser 150 caractères.")
    if description and len(description) > 2000:
        raise ValueError("La description ne peut pas dépasser 2000 caractères.")
    if type_logement not in ("chambre", "studio", "appartement"):
        raise ValueError("Choisis le type de logement.")
    if not id_ville:
        raise ValueError("Choisis la ville.")
    try:
        surface = float(str(surface).replace(",", "."))
        loyer = float(str(loyer).replace(",", "."))
    except ValueError:
        raise ValueError("La surface et le loyer doivent être des nombres.")
    if surface <= 0 or loyer <= 0:
        raise ValueError("La surface et le loyer doivent être supérieurs à 0.")
    date_dispo = lire_date(texte_date_dispo)
    if not durees:
        raise ValueError("Coche au moins une durée acceptée (RG6).")
    if len(photos) > NB_PHOTOS_MAX:
        raise ValueError(f"{NB_PHOTOS_MAX} photos maximum.")
    for nom_fichier, contenu in photos:
        verifier_photo(nom_fichier, contenu)

    # --- Copie des photos puis écriture en base, dans une transaction ---
    chemins = [enregistrer_photo(nom, contenu) for nom, contenu in photos]
    connexion = get_connexion()
    try:
        with connexion:
            curseur = connexion.execute(
                """
                INSERT INTO logement (titre, type_logement, adresse, surface_m2, loyer_mensuel,
                                      est_meuble, description, date_disponibilite,
                                      id_utilisateur, id_ville)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (titre, type_logement, adresse, surface, loyer, 1 if est_meuble else 0,
                 (description or "").strip() or None, date_dispo.isoformat(),
                 id_proprietaire, int(id_ville)),
            )
            id_logement = curseur.lastrowid
            for nb_mois in durees:
                connexion.execute("INSERT INTO accepter (id_logement, nb_mois) VALUES (?, ?)",
                                  (id_logement, int(nb_mois)))
            for ordre, chemin in enumerate(chemins, start=1):
                connexion.execute(
                    "INSERT INTO photo (chemin_fichier, ordre, id_logement) VALUES (?, ?, ?)",
                    (chemin, ordre, id_logement),
                )
        return id_logement
    except Exception:
        # La base a annulé la transaction : on supprime aussi les fichiers copiés
        for chemin in chemins:
            supprimer_fichier_photo(chemin)
        raise
    finally:
        connexion.close()