"""Gestion des mots de passe et de la connexion des utilisateurs."""

import re
import sqlite3

import bcrypt

from services.db import get_connexion

# Format d'email : texte@texte.extension (au moins 2 lettres après le point)
FORMAT_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$")


def hacher_mot_de_passe(mot_de_passe):
    """Transforme un mot de passe en empreinte bcrypt (à stocker en base)."""
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verifier_mot_de_passe(mot_de_passe, empreinte):
    """Retourne True si le mot de passe correspond à l'empreinte."""
    return bcrypt.checkpw(mot_de_passe.encode("utf-8"), empreinte.encode("utf-8"))


def connecter(email, mot_de_passe):
    """
    Vérifie les identifiants.
    Retourne l'utilisateur si tout est correct, sinon None.
    """
    connexion = get_connexion()
    try:
        utilisateur = connexion.execute(
            "SELECT * FROM utilisateur WHERE email = ?",   # requête paramétrée
            (email.strip().lower(),),
        ).fetchone()
    finally:
        connexion.close()

    if utilisateur is None:
        return None
    if utilisateur["est_bloque"] == 1:
        return None
    if not verifier_mot_de_passe(mot_de_passe, utilisateur["mot_de_passe_hash"]):
        return None
    return utilisateur


def creer_compte(nom, prenom, email, mot_de_passe, role, consentement_rgpd):
    """
    Crée un compte étudiant ou propriétaire.
    Retourne l'identifiant du nouvel utilisateur.
    Lève une ValueError avec un message clair si une donnée est incorrecte.
    """
    nom = nom.strip()
    prenom = prenom.strip()
    email = email.strip().lower()

    # Vérifications avant d'écrire dans la base
    if not nom or not prenom or not email or not mot_de_passe:
        raise ValueError("Tous les champs sont obligatoires.")
    if not FORMAT_EMAIL.match(email) or len(email) > 100:
        raise ValueError("L'adresse email n'est pas valide.")
    if len(nom) > 50 or len(prenom) > 50:
        raise ValueError("Le nom et le prénom ne peuvent pas dépasser 50 caractères.")
    if len(mot_de_passe) < 8:
        raise ValueError("Le mot de passe doit contenir au moins 8 caractères.")
    if role not in ("etudiant", "proprietaire"):
        raise ValueError("Choisis : étudiant ou propriétaire.")
    if not consentement_rgpd:
        raise ValueError("Tu dois accepter la politique de confidentialité.")

    connexion = get_connexion()
    try:
        curseur = connexion.execute(
            """
            INSERT INTO utilisateur
                (nom, prenom, email, mot_de_passe_hash, role, consentement_rgpd)
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (nom, prenom, email, hacher_mot_de_passe(mot_de_passe), role),
        )
        connexion.commit()
        return curseur.lastrowid
    except sqlite3.IntegrityError:
        # La contrainte UNIQUE sur l'email a bloqué l'insertion
        raise ValueError("Cet email est déjà utilisé.")
    finally:
        connexion.close()


# Petit test : python -m services.auth
if __name__ == "__main__":
    print("Bon mot de passe   :", connecter("lea@liboso.test", "Liboso2026!") is not None)
    print("Mauvais mot de passe:", connecter("lea@liboso.test", "faux") is not None)
    print("Email inconnu      :", connecter("personne@liboso.test", "Liboso2026!") is not None)