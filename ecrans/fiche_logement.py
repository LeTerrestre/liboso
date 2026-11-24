"""Écran 05 : fiche détaillée d'un logement."""

import flet as ft

from services.db import get_logement, lister_durees_acceptees, lister_photos
from services.photos import lire_photo


def vignette_photo(chemin_fichier, cle):
    """Retourne une image, ou un cadre gris si le fichier est introuvable."""
    contenu = lire_photo(chemin_fichier)
    if contenu is None:
        return ft.Container(
            key=cle,
            bgcolor=ft.Colors.GREY_300,
            border_radius=12,
            alignment=ft.Alignment.CENTER,
            content=ft.Icon(ft.Icons.IMAGE_NOT_SUPPORTED, color=ft.Colors.GREY_600, size=40),
        )
    return ft.Image(key=cle, src=contenu, fit=ft.BoxFit.COVER, border_radius=12)


def carrousel_photos(photos):
    """
    Affiche les photos une par une.
    On change de photo en glissant le doigt (téléphone) ou avec les flèches (PC).
    """
    nb = len(photos)
    position = {"index": 0}          # photo affichée actuellement

    # AnimatedSwitcher : fait un fondu quand on remplace la photo affichée
    zone_photo = ft.AnimatedSwitcher(
        content=vignette_photo(photos[0]["chemin_fichier"], "photo-0"),
        duration=300,
        transition=ft.AnimatedSwitcherTransition.FADE,
    )
    compteur = ft.Text(f"1 / {nb}", color=ft.Colors.WHITE, size=12, weight=ft.FontWeight.BOLD)
    points = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=6)

    def dessiner_points():
        points.controls = [
            ft.Container(
                width=10 if i == position["index"] else 7,
                height=10 if i == position["index"] else 7,
                border_radius=5,
                bgcolor="#0B6E69" if i == position["index"] else ft.Colors.GREY_400,
            )
            for i in range(nb)
        ]
        compteur.value = f"{position['index'] + 1} / {nb}"

    def montrer(index):
        """Affiche la photo numéro `index` (on revient au début après la dernière)."""
        position["index"] = index % nb
        zone_photo.content = vignette_photo(photos[position["index"]]["chemin_fichier"],
                                            f"photo-{position['index']}")
        dessiner_points()
        zone_photo.update()
        points.update()
        compteur.update()

    def glisser(e):
        # Vitesse négative = le doigt part vers la gauche = photo suivante
        vitesse = e.primary_velocity or 0
        if vitesse < -100:
            montrer(position["index"] + 1)
        elif vitesse > 100:
            montrer(position["index"] - 1)

    def fleche(icone, decalage, cote):
        return ft.Container(
            content=ft.IconButton(icon=icone, icon_color=ft.Colors.WHITE,
                                  bgcolor=ft.Colors.BLACK_38,
                                  on_click=lambda e: montrer(position["index"] + decalage)),
            left=8 if cote == "gauche" else None,
            right=8 if cote == "droite" else None,
            top=86,
            visible=nb > 1,
        )

    dessiner_points()

    return ft.Column(
        spacing=8,
        controls=[
            ft.Stack(
                height=220,
                fit=ft.StackFit.EXPAND,      # la photo remplit tout le cadre
                controls=[
                    ft.GestureDetector(content=zone_photo, on_horizontal_drag_end=glisser),
                    fleche(ft.Icons.CHEVRON_LEFT, -1, "gauche"),
                    fleche(ft.Icons.CHEVRON_RIGHT, +1, "droite"),
                    ft.Container(   # compteur « 2 / 3 » en haut à droite
                        content=compteur,
                        bgcolor=ft.Colors.BLACK_54,
                        border_radius=10,
                        padding=ft.Padding(left=8, right=8, top=3, bottom=3),
                        right=10,
                        top=10,
                    ),
                ],
            ),
            points,
        ],
    )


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

    # Carrousel de photos
    if photos:
        bandeau = carrousel_photos(photos)
    else:
        bandeau = ft.Text("Pas encore de photo pour ce logement.", italic=True)

    texte_durees = ", ".join(f"{n} mois" for n in durees) if durees else "non précisé"

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.TextButton("Retour", icon=ft.Icons.ARROW_BACK,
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