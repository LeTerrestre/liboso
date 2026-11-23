"""Écran 02 : inscription (étudiant ou propriétaire, consentement RGPD)."""

import flet as ft

from services.auth import connecter, creer_compte


def ecran_inscription(afficher):
    """Construit l'écran d'inscription."""
    champ_prenom = ft.TextField(label="Prénom", autofocus=True)
    champ_nom = ft.TextField(label="Nom")
    champ_email = ft.TextField(label="Email", keyboard_type=ft.KeyboardType.EMAIL)
    champ_mot_de_passe = ft.TextField(
        label="Mot de passe (8 caractères minimum)",
        password=True,
        can_reveal_password=True,
    )
    choix_role = ft.RadioGroup(
        value="etudiant",
        content=ft.Row(
            controls=[
                ft.Radio(value="etudiant", label="Étudiant"),
                ft.Radio(value="proprietaire", label="Propriétaire"),
            ]
        ),
    )
    case_rgpd = ft.Checkbox(value=False)
    message = ft.Text("", color=ft.Colors.RED)

    def s_inscrire(e):
        try:
            creer_compte(
                champ_nom.value,
                champ_prenom.value,
                champ_email.value,
                champ_mot_de_passe.value,
                choix_role.value,
                case_rgpd.value,
            )
        except ValueError as erreur:
            message.value = str(erreur)
            message.update()
            return

        # Compte créé : on connecte directement l'utilisateur
        utilisateur = connecter(champ_email.value, champ_mot_de_passe.value)
        afficher("accueil", utilisateur)

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Text("Créer un compte", size=28, weight=ft.FontWeight.BOLD, color="#0B6E69"),
            ft.Text("Je suis :"),
            choix_role,
            champ_prenom,
            champ_nom,
            champ_email,
            champ_mot_de_passe,
            ft.Row(
                controls=[
                    case_rgpd,
                    ft.Text(
                        "J'accepte que Liboso utilise mes données pour gérer mon compte (RGPD).",
                        expand=True,
                    ),
                ],
            ),
            message,
            ft.FilledButton("Créer mon compte", on_click=s_inscrire),
            ft.TextButton("J'ai déjà un compte", on_click=lambda e: afficher("connexion")),
        ],
    )