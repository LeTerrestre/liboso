"""Gestion des mots de passe et de la connexion des utilisateurs."""

import bcrypt

from services.db import get_connexion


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


# Petit test : python -m services.auth
if __name__ == "__main__":
    print("Bon mot de passe   :", connecter("lea@liboso.test", "Liboso2026!") is not None)
    print("Mauvais mot de passe:", connecter("lea@liboso.test", "faux") is not None)
    print("Email inconnu      :", connecter("personne@liboso.test", "Liboso2026!") is not None)