"""Demandes de réservation : création, liste, annulation."""

import calendar
import sqlite3
from datetime import date, datetime

from services.db import get_connexion, periode_deja_reservee

LONGUEUR_MAX_MESSAGE = 1000


def ajouter_mois(depart, nb_mois):
    """Ajoute nb_mois à une date (ex. 31 janvier + 1 mois = 28 ou 29 février)."""
    mois = depart.month - 1 + nb_mois
    annee = depart.year + mois // 12
    mois = mois % 12 + 1
    jour = min(depart.day, calendar.monthrange(annee, mois)[1])
    return date(annee, mois, jour)


def lire_date(texte):
    """Transforme 'JJ/MM/AAAA' en date. Lève une ValueError si le format est faux."""
    try:
        return datetime.strptime(texte.strip(), "%d/%m/%Y").date()
    except (ValueError, AttributeError):
        raise ValueError("La date doit être au format JJ/MM/AAAA (ex. 01/02/2027).")


def creer_demande(id_utilisateur, id_logement, nb_mois, texte_date_entree, message):
    """
    Enregistre une demande de réservation (statut 'en_attente').
    Lève une ValueError avec un message clair si quelque chose ne va pas.
    """
    if not nb_mois:
        raise ValueError("Choisis une durée.")
    nb_mois = int(nb_mois)
    date_entree = lire_date(texte_date_entree)
    if message and len(message) > LONGUEUR_MAX_MESSAGE:
        raise ValueError(f"Le message ne peut pas dépasser {LONGUEUR_MAX_MESSAGE} caractères.")

    if date_entree < date.today():
        raise ValueError("La date d'entrée ne peut pas être dans le passé.")

    connexion = get_connexion()
    try:
        # On verrouille la base en écriture avant les vérifications (voir repondre_demande)
        connexion.execute("BEGIN IMMEDIATE")
        logement = connexion.execute(
            "SELECT date_disponibilite, statut_annonce FROM logement WHERE id_logement = ?",
            (id_logement,),
        ).fetchone()
        if logement is None or logement["statut_annonce"] != "publiee":
            raise ValueError("Ce logement n'est plus disponible.")
        if date_entree.isoformat() < logement["date_disponibilite"]:
            disponible = datetime.strptime(logement["date_disponibilite"], "%Y-%m-%d")
            raise ValueError(f"Ce logement est disponible à partir du {disponible:%d/%m/%Y}.")

        # RG6 : la durée doit faire partie des durées acceptées par le logement
        accepte = connexion.execute(
            "SELECT 1 FROM accepter WHERE id_logement = ? AND nb_mois = ?",
            (id_logement, nb_mois),
        ).fetchone()
        if accepte is None:
            raise ValueError("Cette durée n'est pas acceptée pour ce logement.")

        date_sortie = ajouter_mois(date_entree, nb_mois)

        # Le logement ne doit pas être déjà réservé sur ces dates
        if periode_deja_reservee(connexion, id_logement,
                                 date_entree.isoformat(), date_sortie.isoformat()):
            raise ValueError("Ce logement est déjà réservé sur une partie de cette période.")

        connexion.execute(
            """
            INSERT INTO demande
                (date_entree, date_sortie, message, id_utilisateur, id_logement, nb_mois)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (date_entree.isoformat(), date_sortie.isoformat(), (message or "").strip() or None,
             id_utilisateur, id_logement, nb_mois),
        )
        connexion.commit()
    except sqlite3.IntegrityError:
        # L'index unique de la RG14 a bloqué l'insertion
        raise ValueError("Tu as déjà une demande en attente pour ce logement.")
    finally:
        connexion.close()


def lister_demandes_etudiant(id_utilisateur):
    """Retourne les demandes d'un étudiant, les plus récentes d'abord."""
    connexion = get_connexion()
    try:
        return connexion.execute(
            """
            SELECT d.id_demande, d.date_entree, d.date_sortie, d.nb_mois,
                   d.statut_demande, l.titre, l.loyer_mensuel, v.nom_ville,
                   p.prenom AS prenom_proprietaire, p.email AS email_proprietaire,
                   p.telephone AS telephone_proprietaire
            FROM demande AS d
            JOIN logement AS l ON l.id_logement = d.id_logement
            JOIN ville AS v ON v.id_ville = l.id_ville
            JOIN utilisateur AS p ON p.id_utilisateur = l.id_utilisateur
            WHERE d.id_utilisateur = ?
            ORDER BY d.date_demande DESC, d.id_demande DESC
            """,
            (id_utilisateur,),
        ).fetchall()
    finally:
        connexion.close()


def annuler_demande(id_demande, id_utilisateur):
    """RG15 : seul l'étudiant annule, et seulement une demande en attente."""
    connexion = get_connexion()
    try:
        curseur = connexion.execute(
            """
            UPDATE demande SET statut_demande = 'annulee'
            WHERE id_demande = ? AND id_utilisateur = ? AND statut_demande = 'en_attente'
            """,
            (id_demande, id_utilisateur),
        )
        connexion.commit()
        if curseur.rowcount == 0:
            raise ValueError("Cette demande ne peut plus être annulée.")
    finally:
        connexion.close()