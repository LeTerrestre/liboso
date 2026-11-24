import flet as ft

from ecrans.accueil import ecran_accueil
from ecrans.ajout_logement import ecran_ajout_logement
from ecrans.connexion import ecran_connexion
from ecrans.demande import ecran_demande
from ecrans.espace_proprietaire import ecran_espace_proprietaire
from ecrans.fiche_logement import ecran_fiche_logement
from ecrans.inscription import ecran_inscription
from ecrans.mes_demandes import ecran_mes_demandes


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

    def afficher(nom_ecran, utilisateur=None, id_logement=None):
        """Remplace l'écran affiché par un autre."""
        if utilisateur is not None:
            session["utilisateur"] = utilisateur
        if nom_ecran == "connexion":
            session["utilisateur"] = None          # déconnexion

        connecte = session["utilisateur"]

        # Chaque rôle a sa propre page d'accueil
        if nom_ecran == "accueil" and connecte["role"] == "proprietaire":
            nom_ecran = "espace_proprietaire"

        page.controls.clear()
        if nom_ecran == "connexion":
            page.add(ecran_connexion(afficher))
        elif nom_ecran == "inscription":
            page.add(ecran_inscription(afficher))
        elif nom_ecran == "accueil":
            page.add(ecran_accueil(afficher, connecte))
        elif nom_ecran == "espace_proprietaire":
            page.add(ecran_espace_proprietaire(afficher, connecte))
        elif nom_ecran == "ajout_logement":
            page.add(ecran_ajout_logement(afficher, connecte))
        elif nom_ecran == "fiche":
            page.add(ecran_fiche_logement(afficher, connecte, id_logement))
        elif nom_ecran == "demande":
            page.add(ecran_demande(afficher, connecte, id_logement))
        elif nom_ecran == "mes_demandes":
            page.add(ecran_mes_demandes(afficher, connecte))
        page.update()

    afficher("connexion")


ft.run(main)