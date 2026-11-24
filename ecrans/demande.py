"""Écran 06 : demande de réservation."""

import flet as ft

from services.db import get_logement, lister_durees_acceptees
from services.demandes import creer_demande


def ecran_demande(afficher, utilisateur, id_logement):
    """Formulaire de demande de réservation pour un logement."""
    logement = get_logement(id_logement)
    durees = lister_durees_acceptees(id_logement)

    choix_duree = ft.Dropdown(
        label="Durée du séjour",
        options=[ft.DropdownOption(key=str(n), text=f"{n} mois") for n in durees],
    )
    champ_date = ft.TextField(label="Date d'entrée (JJ/MM/AAAA)", hint_text="01/02/2027")
    champ_message = ft.TextField(
        label="Message au propriétaire (facultatif)",
        multiline=True,
        min_lines=3,
        max_lines=5,
    )
    total = ft.Text("Total estimé : choisis une durée", size=16, weight=ft.FontWeight.BOLD)
    message_erreur = ft.Text("", color=ft.Colors.RED)

    def calculer_total(e):
        if choix_duree.value:
            montant = logement["loyer_mensuel"] * int(choix_duree.value)
            total.value = f"Total estimé : {montant:.0f} € ({choix_duree.value} mois × {logement['loyer_mensuel']:.0f} €)"
        total.update()

    choix_duree.on_select = calculer_total

    def envoyer(e):
        try:
            creer_demande(
                utilisateur["id_utilisateur"],
                id_logement,
                choix_duree.value,
                champ_date.value,
                champ_message.value,
            )
        except ValueError as erreur:
            message_erreur.value = str(erreur)
            message_erreur.update()
            return
        afficher("mes_demandes")

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.TextButton("Retour au logement", icon=ft.Icons.ARROW_BACK,
                          on_click=lambda e: afficher("fiche", id_logement=id_logement)),
            ft.Text("Demande de réservation", size=24, weight=ft.FontWeight.BOLD, color="#0B6E69"),
            ft.Text(f"{logement['titre']} · {logement['nom_ville']}"),
            ft.Text(f"{logement['loyer_mensuel']:.0f} € / mois"),
            choix_duree,
            champ_date,
            total,
            champ_message,
            message_erreur,
            ft.FilledButton("Envoyer la demande", icon=ft.Icons.SEND, on_click=envoyer),
            ft.Text("Le paiement se règle directement avec le propriétaire après acceptation.",
                    size=12, italic=True),
        ],
    )