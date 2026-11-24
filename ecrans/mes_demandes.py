"""Écran 07 : mes demandes (étudiant)."""

import flet as ft

from services.demandes import annuler_demande, lister_demandes_etudiant

# Libellé et couleur de chaque statut (RG14)
STATUTS = {
    "en_attente": ("En attente", ft.Colors.ORANGE),
    "acceptee": ("Acceptée", ft.Colors.GREEN),
    "refusee": ("Refusée", ft.Colors.RED),
    "annulee": ("Annulée", ft.Colors.GREY),
}


def format_date(iso):
    """'2027-01-15' -> '15/01/2027'"""
    annee, mois, jour = iso.split("-")
    return f"{jour}/{mois}/{annee}"


def ecran_mes_demandes(afficher, utilisateur):
    """Liste des demandes de l'étudiant connecté, avec annulation possible."""
    message = ft.Text("", color=ft.Colors.RED)
    liste = ft.Column(spacing=8)

    def remplir_liste():
        liste.controls.clear()
        demandes = lister_demandes_etudiant(utilisateur["id_utilisateur"])
        if not demandes:
            liste.controls.append(ft.Text("Tu n'as encore envoyé aucune demande.", italic=True))
        for d in demandes:
            libelle, couleur = STATUTS[d["statut_demande"]]
            badge = ft.Container(
                content=ft.Text(libelle, color=ft.Colors.WHITE, size=12, weight=ft.FontWeight.BOLD),
                bgcolor=couleur,
                border_radius=12,
                padding=ft.Padding(left=10, right=10, top=4, bottom=4),
            )
            bouton = None
            if d["statut_demande"] == "en_attente":
                bouton = ft.TextButton(
                    "Annuler",
                    on_click=lambda e, id=d["id_demande"]: annuler(id),
                )
            liste.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=12,
                        content=ft.Column(
                            spacing=4,
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Text(d["titre"], weight=ft.FontWeight.BOLD, expand=True),
                                        badge,
                                    ],
                                ),
                                ft.Text(f"{d['nom_ville']} · {d['nb_mois']} mois"),
                                ft.Text(f"Du {format_date(d['date_entree'])} au {format_date(d['date_sortie'])}"),
                            ] + ([bouton] if bouton else []),
                        ),
                    )
                )
            )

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
            ft.TextButton("Retour à la recherche", icon=ft.Icons.ARROW_BACK,
                          on_click=lambda e: afficher("accueil")),
            ft.Text("Mes demandes", size=24, weight=ft.FontWeight.BOLD, color="#0B6E69"),
            message,
            liste,
        ],
    )