"""Écran 01 : connexion."""

import flet as ft

from services.auth import connecter


def ecran_connexion(afficher):
    """Construit l'écran de connexion. `afficher` sert à changer d'écran."""
    champ_email = ft.TextField(
        label="Email",
        keyboard_type=ft.KeyboardType.EMAIL,
        autofocus=True,
    )
    champ_mot_de_passe = ft.TextField(
        label="Mot de passe",
        password=True,
        can_reveal_password=True,
    )
    message = ft.Text("", color=ft.Colors.RED)

    def se_connecter(e):
        if not champ_email.value or not champ_mot_de_passe.value:
            message.value = "Remplis l'email et le mot de passe."
            message.update()
            return

        utilisateur = connecter(champ_email.value, champ_mot_de_passe.value)
        if utilisateur is None:
            message.value = "Email ou mot de passe incorrect."
            message.update()
            return

        afficher("accueil", utilisateur)

    return ft.Column(
        spacing=16,
        controls=[
            ft.Text("Liboso", size=32, weight=ft.FontWeight.BOLD, color="#0B6E69"),
            ft.Text("Ton logement étudiant au Benelux"),
            champ_email,
            champ_mot_de_passe,
            message,
            ft.FilledButton("Se connecter", on_click=se_connecter),
            ft.TextButton("Créer un compte", on_click=lambda e: afficher("inscription")),
        ],
    )