"""Écran 05 : fiche détaillée d'un logement."""

import flet as ft

from services.db import get_logement, lister_durees_acceptees, lister_photos
from services.photos import lire_photo


def vignette_photo(chemin_fichier):
    """Retourne une image, ou un cadre gris si le fichier est introuvable."""
    contenu = lire_photo(chemin_fichier)
    if contenu is None:
        return ft.Container(
            width=260,
            height=180,
            bgcolor=ft.Colors.GREY_300,
            border_radius=12,
            alignment=ft.Alignment.CENTER,
            content=ft.Icon(ft.Icons.IMAGE_NOT_SUPPORTED, color=ft.Colors.GREY_600, size=40),
        )
    return ft.Image(src=contenu, width=260, height=180, fit=ft.BoxFit.COVER, border_radius=12)


def ligne_info(libelle, valeur):
    """Une ligne « libellé : valeur » de la fiche."""
    return ft.Row(
        controls=[
            ft.Text(libelle, weight=ft.FontWeight.BOLD, width=130),
            ft.Text(valeur, expand=True),
        ]
    )


def ecran_fiche_logement(afficher, utilisateur, id_logement):
    """Construit la fiche d'un logement."""
    logement = get_logement(id_logement)
    photos = lister_photos(id_logement)
    durees = lister_durees_acceptees(id_logement)

    # Bandeau de photos (défilement horizontal)
    if photos:
        bandeau = ft.Row(
            scroll=ft.ScrollMode.AUTO,
            controls=[vignette_photo(photo["chemin_fichier"]) for photo in photos],
        )
    else:
        bandeau = ft.Text("Pas encore de photo pour ce logement.", italic=True)

    texte_durees = ", ".join(f"{n} mois" for n in durees) if durees else "non précisé"

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.TextButton("Retour à la recherche", icon=ft.Icons.ARROW_BACK,
                          on_click=lambda e: afficher("accueil")),
            bandeau,
            ft.Text(logement["titre"], size=24, weight=ft.FontWeight.BOLD),
            ft.Text(f"{logement['loyer_mensuel']:.0f} € / mois", size=20, color="#0B6E69",
                    weight=ft.FontWeight.BOLD),
            ligne_info("Adresse", f"{logement['adresse']}, {logement['code_postal']} "
                                  f"{logement['nom_ville']} ({logement['nom_pays']})"),
            ligne_info("Type", logement["type_logement"]),
            ligne_info("Surface", f"{logement['surface_m2']:.0f} m²"),
            ligne_info("Meublé", "oui" if logement["est_meuble"] else "non"),
            ligne_info("Disponible le", logement["date_disponibilite"]),
            ligne_info("Durées", texte_durees),
            ligne_info("Propriétaire", logement["prenom_proprietaire"]),
            ft.Text("Description", weight=ft.FontWeight.BOLD),
            ft.Text(logement["description"] or "Pas de description."),
            ft.FilledButton(
                "Demander à réserver",
                icon=ft.Icons.EVENT_AVAILABLE,
                # Seul un étudiant peut envoyer une demande
                visible=utilisateur["role"] == "etudiant",
                on_click=lambda e: afficher("demande", id_logement=id_logement),
            ),
        ],
    )