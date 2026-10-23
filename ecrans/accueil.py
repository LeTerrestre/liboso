"""Écran 03 : accueil (version provisoire)."""

import flet as ft

from services.db import lister_logements_publies


def ecran_accueil(afficher, utilisateur):
    """Affiche un message de bienvenue et la liste des logements publiés."""
    liste = ft.Column(spacing=4)
    for logement in lister_logements_publies():
        liste.controls.append(
            ft.ListTile(
                title=ft.Text(logement["titre"]),
                subtitle=ft.Text(f"{logement['nom_ville']} · {logement['loyer_mensuel']:.0f} € / mois"),
            )
        )

    return ft.Column(
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Text(f"Bonjour {utilisateur['prenom']} !", size=24, weight=ft.FontWeight.BOLD),
            ft.Text(f"Connecté en tant que : {utilisateur['role']}"),
            liste,
            ft.TextButton("Se déconnecter", on_click=lambda e: afficher("connexion")),
        ],
    )