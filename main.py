import flet as ft

from ecrans.accueil import ecran_accueil
from ecrans.ajout_logement import ecran_ajout_logement
from ecrans.connexion import ecran_connexion
from ecrans.demande import ecran_demande
from ecrans.espace_admin import ecran_espace_admin
from ecrans.espace_proprietaire import ecran_espace_proprietaire
from ecrans.fiche_logement import ecran_fiche_logement
from ecrans.inscription import ecran_inscription
from ecrans.mes_demandes import ecran_mes_demandes

# Écrans « racine » : pas de bouton Retour, l'historique repart de zéro
ECRANS_RACINE = ("connexion", "accueil", "espace_proprietaire", "espace_admin")
# Formulaires : une fois envoyés, on ne doit pas pouvoir y revenir avec Retour
FORMULAIRES = ("demande", "ajout_logement")


def main(page: ft.Page):
    page.title = "Liboso"
    page.window.width = 400    # largeur d'un téléphone
    page.window.height = 800
    page.padding = 24

    # Thème : toutes les couleurs sont calculées à partir du vert-bleu de Liboso
    page.theme = ft.Theme(color_scheme_seed="#0B6E69")
    page.theme_mode = ft.ThemeMode.LIGHT

    # La session garde l'utilisateur connecté pendant qu'on change d'écran
    session = {"utilisateur": None}
    # Historique de navigation : liste de (nom_ecran, id_logement)
    historique = []

    def construire(nom_ecran, id_logement, connecte):
        """Retourne le contenu de l'écran demandé."""
        if nom_ecran == "connexion":
            return ecran_connexion(afficher)
        if nom_ecran == "inscription":
            return ecran_inscription(afficher)
        if nom_ecran == "accueil":
            return ecran_accueil(afficher, connecte)
        if nom_ecran == "espace_proprietaire":
            return ecran_espace_proprietaire(afficher, connecte)
        if nom_ecran == "espace_admin":
            return ecran_espace_admin(afficher, connecte)
        if nom_ecran == "ajout_logement":
            return ecran_ajout_logement(afficher, connecte)
        if nom_ecran == "fiche":
            return ecran_fiche_logement(afficher, connecte, id_logement)
        if nom_ecran == "demande":
            return ecran_demande(afficher, connecte, id_logement)
        if nom_ecran == "mes_demandes":
            return ecran_mes_demandes(afficher, connecte)
        raise ValueError(f"Écran inconnu : {nom_ecran}")

    def afficher(nom_ecran, utilisateur=None, id_logement=None):
        """Affiche un écran. afficher("retour") revient à l'écran précédent."""
        if nom_ecran == "retour":
            if len(historique) < 2:
                return                      # rien avant : on reste sur place
            historique.pop()                # on quitte l'écran actuel
            nom_ecran, id_logement = historique.pop()

        if utilisateur is not None:
            session["utilisateur"] = utilisateur
        if nom_ecran == "connexion":
            session["utilisateur"] = None          # déconnexion
        connecte = session["utilisateur"]

        # Chaque rôle a sa propre page d'accueil
        if nom_ecran == "accueil" and connecte["role"] == "proprietaire":
            nom_ecran = "espace_proprietaire"
        if nom_ecran == "accueil" and connecte["role"] == "admin":
            nom_ecran = "espace_admin"

        # --- Mise à jour de l'historique ---
        if nom_ecran in ECRANS_RACINE:
            historique.clear()
        elif historique and historique[-1][0] in FORMULAIRES:
            historique.pop()                # formulaire envoyé : on l'oublie
        if (nom_ecran, id_logement) in historique:
            # Écran déjà visité : on revient à lui au lieu de l'empiler une 2e fois
            del historique[historique.index((nom_ecran, id_logement)):]
        historique.append((nom_ecran, id_logement))

        # --- Affichage : bouton Retour en haut, sauf sur les écrans racine ---
        page.controls.clear()
        if nom_ecran not in ECRANS_RACINE:
            page.add(ft.TextButton("Retour", icon=ft.Icons.ARROW_BACK,
                                   on_click=lambda e: afficher("retour")))
        page.add(construire(nom_ecran, id_logement, connecte))
        page.update()

    def touche(e):
        # Sur PC, la touche Échap fait aussi « Retour »
        if e.key == "Escape":
            afficher("retour")

    page.on_keyboard_event = touche
    afficher("connexion")


ft.run(main)