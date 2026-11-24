"""Écran 09 : ajouter un logement (avec photos), envoyé pour validation."""

from pathlib import Path

import flet as ft

from services.db import lister_villes
from services.photos import NB_PHOTOS_MAX
from services.proprietaire import creer_logement


def ecran_ajout_logement(afficher, utilisateur):
    """Formulaire d'ajout d'un logement par un propriétaire."""
    champ_titre = ft.TextField(label="Titre de l'annonce")
    choix_type = ft.Dropdown(
        label="Type",
        expand=True,
        options=[ft.DropdownOption(key=t, text=t.capitalize())
                 for t in ("chambre", "studio", "appartement")],
    )
    choix_ville = ft.Dropdown(
        label="Ville",
        expand=True,
        options=[ft.DropdownOption(key=str(v["id_ville"]), text=v["nom_ville"])
                 for v in lister_villes()],
    )
    champ_adresse = ft.TextField(label="Adresse (rue et numéro)")
    champ_surface = ft.TextField(label="Surface (m²)", expand=True,
                                 keyboard_type=ft.KeyboardType.NUMBER)
    champ_loyer = ft.TextField(label="Loyer (€ / mois)", expand=True,
                               keyboard_type=ft.KeyboardType.NUMBER)
    case_meuble = ft.Checkbox(label="Meublé", value=False)
    champ_date = ft.TextField(label="Disponible le (JJ/MM/AAAA)", hint_text="01/02/2027")
    champ_description = ft.TextField(label="Description", multiline=True,
                                     min_lines=3, max_lines=6)
    cases_durees = [ft.Checkbox(label=f"{n} mois", data=n) for n in (6, 8, 10, 12)]

    # Photos choisies : liste de (nom_fichier, contenu_en_bytes)
    photos_choisies = []
    zone_photos = ft.Row(scroll=ft.ScrollMode.AUTO)
    texte_photos = ft.Text(f"0 / {NB_PHOTOS_MAX} photo")
    message = ft.Text("", color=ft.Colors.RED)

    def afficher_photos():
        zone_photos.controls.clear()
        for index, (nom, contenu) in enumerate(photos_choisies):
            zone_photos.controls.append(
                ft.Stack(
                    width=110,
                    height=90,
                    controls=[
                        ft.Image(src=contenu, width=110, height=90,
                                 fit=ft.BoxFit.COVER, border_radius=8),
                        ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color=ft.Colors.WHITE,
                            bgcolor=ft.Colors.BLACK_54,
                            icon_size=16,
                            right=0,
                            top=0,
                            tooltip="Retirer cette photo",
                            on_click=lambda e, i=index: retirer_photo(i),
                        ),
                    ],
                )
            )
        texte_photos.value = f"{len(photos_choisies)} / {NB_PHOTOS_MAX} photo(s)"

    def ajouter_photos(fichiers):
        """Ajoute les fichiers choisis (sans dépasser le maximum)."""
        for fichier in fichiers:
            if len(photos_choisies) >= NB_PHOTOS_MAX:
                message.value = f"{NB_PHOTOS_MAX} photos maximum : les suivantes sont ignorées."
                break
            contenu = fichier.bytes
            if contenu is None and fichier.path:
                contenu = Path(fichier.path).read_bytes()
            if contenu:
                photos_choisies.append((fichier.name, contenu))
        afficher_photos()

    def retirer_photo(index):
        photos_choisies.pop(index)
        afficher_photos()
        zone_photos.update()
        texte_photos.update()

    async def choisir_photos(e):
        # Ouvre l'explorateur de fichiers de l'appareil (PC ou téléphone)
        fichiers = await ft.FilePicker().pick_files(
            dialog_title="Choisis les photos du logement",
            file_type=ft.FilePickerFileType.IMAGE,
            allow_multiple=True,
            with_data=True,
        )
        if not fichiers:          # l'utilisateur a annulé
            return
        message.value = ""
        ajouter_photos(fichiers)
        zone_photos.update()
        texte_photos.update()
        message.update()

    def envoyer(e):
        try:
            creer_logement(
                utilisateur["id_utilisateur"],
                champ_titre.value,
                choix_type.value,
                champ_adresse.value,
                choix_ville.value,
                champ_surface.value,
                champ_loyer.value,
                case_meuble.value,
                champ_date.value,
                champ_description.value,
                [case.data for case in cases_durees if case.value],
                photos_choisies,
            )
        except ValueError as erreur:
            message.value = str(erreur)
            message.update()
            return
        afficher("espace_proprietaire")

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.TextButton("Retour", icon=ft.Icons.ARROW_BACK,
                          on_click=lambda e: afficher("espace_proprietaire")),
            ft.Text("Ajouter un logement", size=24, weight=ft.FontWeight.BOLD, color="#0B6E69"),
            champ_titre,
            ft.Row(controls=[choix_type, choix_ville]),
            champ_adresse,
            ft.Row(controls=[champ_surface, champ_loyer]),
            case_meuble,
            champ_date,
            ft.Text("Durées acceptées", weight=ft.FontWeight.BOLD),
            ft.Row(wrap=True, controls=cases_durees),
            champ_description,
            ft.Text("Photos", weight=ft.FontWeight.BOLD),
            ft.Row(controls=[
                ft.OutlinedButton("Choisir des photos", icon=ft.Icons.ADD_PHOTO_ALTERNATE,
                                  on_click=choisir_photos),
                texte_photos,
            ]),
            zone_photos,
            message,
            ft.FilledButton("Envoyer pour validation", icon=ft.Icons.SEND, on_click=envoyer),
            ft.Text("L'annonce sera visible après validation par l'administrateur.",
                    size=12, italic=True),
        ],
    )