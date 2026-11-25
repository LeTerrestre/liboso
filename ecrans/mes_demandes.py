"""Écran 07 : mes demandes (étudiant)."""

import flet as ft

from ecrans.composants import badge, format_date
from services.demandes import annuler_demande, lister_demandes_etudiant


def ecran_mes_demandes(afficher, utilisateur):
    """Liste des demandes de l'étudiant connecté, avec annulation possible."""
    message = ft.Text("", color=ft.Colors.RED)
    liste = ft.Column(spacing=8)

    def carte_demande(d):
        lignes = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(d["titre"], weight=ft.FontWeight.BOLD, expand=True),
                    badge(d["statut_demande"]),
                ],
            ),
            ft.Text(f"{d['nom_ville']} · {d['nb_mois']} mois"),
            ft.Text(f"Du {format_date(d['date_entree'])} au {format_date(d['date_sortie'])}"),
        ]
        if d["statut_demande"] == "acceptee":
            # Demande acceptée : l'étudiant reçoit le contact du propriétaire
            contact = f"Contact : {d['prenom_proprietaire']} · {d['email_proprietaire']}"
            if d["telephone_proprietaire"]:
                contact += f" · {d['telephone_proprietaire']}"
            lignes.append(ft.Text(contact, selectable=True, color="#0B6E69",
                                  weight=ft.FontWeight.BOLD))
        if d["statut_demande"] == "en_attente":
            lignes.append(
                ft.TextButton("Annuler", on_click=lambda e, id=d["id_demande"]: annuler(id))
            )
        return ft.Card(content=ft.Container(padding=12, content=ft.Column(spacing=4, controls=lignes)))

    def remplir_liste():
        liste.controls.clear()
        demandes = lister_demandes_etudiant(utilisateur["id_utilisateur"])
        if not demandes:
            liste.controls.append(ft.Text("Tu n'as encore envoyé aucune demande.", italic=True))
        for d in demandes:
            liste.controls.append(carte_demande(d))

    def annuler(id_demande):
        try:
            annuler_demande(id_demande, utilisateur["id_utilisateur"])
            message.value = ""
        except ValueError as erreur:
            message.value = str(erreur)
        remplir_liste()
        message.update()
        liste.update()

    remplir_liste()

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Text("Mes demandes", size=24, weight=ft.FontWeight.BOLD, color="#0B6E69"),
            message,
            liste,
        ],
    )