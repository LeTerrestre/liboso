import flet as ft

from ecrans.accueil import ecran_accueil
from ecrans.connexion import ecran_connexion
from ecrans.inscription import ecran_inscription


def main(page: ft.Page):
    page.title = "Liboso"
    page.window.width = 400    # largeur d'un téléphone
    page.window.height = 800
    page.padding = 24

    # Thème : toutes les couleurs sont calculées à partir du vert-bleu de Liboso
    page.theme = ft.Theme(color_scheme_seed="#0B6E69")
    page.theme_mode = ft.ThemeMode.LIGHT

    def afficher(nom_ecran, utilisateur=None):
        """Remplace l'écran affiché par un autre."""
        page.controls.clear()
        if nom_ecran == "connexion":
            page.add(ecran_connexion(afficher))
        elif nom_ecran == "inscription":
            page.add(ecran_inscription(afficher))
        elif nom_ecran == "accueil":
            page.add(ecran_accueil(afficher, utilisateur))
        page.update()

    afficher("connexion")


ft.run(main)