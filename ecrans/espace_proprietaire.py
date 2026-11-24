"""Écran 08 : espace propriétaire (demandes reçues et mes logements)."""

import flet as ft

from ecrans.composants import badge, format_date
from services.proprietaire import (
    lister_demandes_recues,
    lister_logements_proprietaire,
    repondre_demande,
)


def ecran_espace_proprietaire(afficher, utilisateur):
    """Tableau de bord du propriétaire."""
    message = ft.Text("", color=ft.Colors.RED)
    zone_demandes = ft.Column(spacing=8)
    zone_logements = ft.Column(spacing=4)

    def carte_demande(d):
        lignes = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[ft.Text(d["titre"], weight=ft.FontWeight.BOLD, expand=True),
                          badge(d["statut_demande"])],
            ),
            ft.Text(f"{d['prenom']} {d['nom']} · {d['nb_mois']} mois"),
            ft.Text(f"Du {format_date(d['date_entree'])} au {format_date(d['date_sortie'])}"),
        ]
        if d["message"]:
            lignes.append(ft.Text(f"« {d['message']} »", italic=True))
        if d["statut_demande"] == "acceptee":
            # Le contact n'est donné qu'après acceptation (RGPD : minimisation)
            lignes.append(ft.Text(f"Contact : {d['email']}", selectable=True))
        if d["statut_demande"] == "en_attente":
            lignes.append(
                ft.Row(
                    controls=[
                        ft.FilledButton("Accepter",
                                        on_click=lambda e, id=d["id_demande"]: repondre(id, True)),
                        ft.OutlinedButton("Refuser",
                                          on_click=lambda e, id=d["id_demande"]: repondre(id, False)),
                    ]
                )
            )
        return ft.Card(content=ft.Container(padding=12, content=ft.Column(spacing=4, controls=lignes)))

    def remplir():
        zone_demandes.controls.clear()
        demandes = lister_demandes_recues(utilisateur["id_utilisateur"])
        if not demandes:
            zone_demandes.controls.append(ft.Text("Aucune demande reçue pour l'instant.", italic=True))
        for d in demandes:
            zone_demandes.controls.append(carte_demande(d))

        zone_logements.controls.clear()
        logements = lister_logements_proprietaire(utilisateur["id_utilisateur"])
        if not logements:
            zone_logements.controls.append(ft.Text("Tu n'as encore publié aucun logement.", italic=True))
        for l in logements:
            sous_titre = f"{l['nom_ville']} · {l['loyer_mensuel']:.0f} € / mois"
            if l["nb_en_attente"]:
                sous_titre += f" · {l['nb_en_attente']} demande(s) en attente"
            zone_logements.controls.append(
                ft.ListTile(
                    title=ft.Text(l["titre"]),
                    subtitle=ft.Text(sous_titre),
                    trailing=badge(l["statut_annonce"]),
                    on_click=lambda e, id=l["id_logement"]: afficher("fiche", id_logement=id),
                )
            )

    def repondre(id_demande, accepter):
        try:
            repondre_demande(id_demande, utilisateur["id_utilisateur"], accepter)
            message.value = ""
        except ValueError as erreur:
            message.value = str(erreur)
        remplir()
        message.update()
        zone_demandes.update()
        zone_logements.update()

    remplir()

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(f"Bonjour {utilisateur['prenom']} !", size=24,
                            weight=ft.FontWeight.BOLD, expand=True),
                    ft.TextButton("Se déconnecter", on_click=lambda e: afficher("connexion")),
                ],
            ),
            ft.Text("Espace propriétaire", color="#0B6E69", weight=ft.FontWeight.BOLD),
            ft.FilledButton("Ajouter un logement", icon=ft.Icons.ADD_HOME,
                            on_click=lambda e: afficher("ajout_logement")),
            message,
            ft.Text("Demandes reçues", size=18, weight=ft.FontWeight.BOLD),
            zone_demandes,
            ft.Text("Mes logements", size=18, weight=ft.FontWeight.BOLD),
            zone_logements,
        ],
    )