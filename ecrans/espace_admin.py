"""Écran 10 : administration (annonces à valider, photos, utilisateurs)."""

import flet as ft

from services.admin import (
    changer_blocage,
    decider_annonce,
    lister_annonces_a_valider,
    lister_utilisateurs,
    supprimer_photo,
)
from services.db import lister_photos
from services.photos import lire_photo


def miniature(photo, action_supprimer):
    """Petite photo avec un bouton pour la supprimer."""
    contenu = lire_photo(photo["chemin_fichier"])
    if contenu is None:
        image = ft.Container(width=100, height=75, bgcolor=ft.Colors.GREY_300, border_radius=8,
                             alignment=ft.Alignment.CENTER,
                             content=ft.Icon(ft.Icons.IMAGE_NOT_SUPPORTED, color=ft.Colors.GREY_600))
    else:
        image = ft.Image(src=contenu, width=100, height=75, fit=ft.BoxFit.COVER, border_radius=8)
    return ft.Stack(
        width=100,
        height=75,
        controls=[
            image,
            ft.IconButton(
                icon=ft.Icons.DELETE,
                icon_color=ft.Colors.WHITE,
                bgcolor=ft.Colors.RED_400,
                icon_size=16,
                right=0,
                top=0,
                tooltip="Supprimer cette photo",
                on_click=lambda e: action_supprimer(photo["id_photo"]),
            ),
        ],
    )


def ecran_espace_admin(afficher, utilisateur):
    """Tableau de bord de l'administrateur."""
    message = ft.Text("", color=ft.Colors.RED)
    contenu = ft.Column(spacing=8)
    onglet = {"actif": "annonces"}

    bouton_annonces = ft.FilledButton("Annonces", icon=ft.Icons.HOME_WORK,
                                      on_click=lambda e: changer_onglet("annonces"))
    bouton_utilisateurs = ft.OutlinedButton("Utilisateurs", icon=ft.Icons.PEOPLE,
                                            on_click=lambda e: changer_onglet("utilisateurs"))

    # ---------- Annonces à valider ----------
    def carte_annonce(a):
        photos = lister_photos(a["id_logement"])
        zone_photos = (
            ft.Row(scroll=ft.ScrollMode.AUTO,
                   controls=[miniature(p, action) for p in photos])
            if photos else ft.Text("Aucune photo.", italic=True)
        )
        return ft.Card(content=ft.Container(padding=12, content=ft.Column(spacing=6, controls=[
            ft.Text(a["titre"], weight=ft.FontWeight.BOLD),
            ft.Text(f"{a['nom_ville']} · {a['type_logement']} · {a['loyer_mensuel']:.0f} € / mois"),
            ft.Text(f"Propriétaire : {a['prenom']} {a['nom']}"),
            zone_photos,
            ft.Row(wrap=True, controls=[
                ft.FilledButton("Publier", icon=ft.Icons.CHECK,
                                on_click=lambda e, id=a["id_logement"]: decider(id, True)),
                ft.OutlinedButton("Rejeter", icon=ft.Icons.CLOSE,
                                  on_click=lambda e, id=a["id_logement"]: decider(id, False)),
                ft.TextButton("Voir la fiche",
                              on_click=lambda e, id=a["id_logement"]: afficher("fiche", id_logement=id)),
            ]),
        ])))

    def action(id_photo):
        executer(supprimer_photo, id_photo)

    def decider(id_logement, publier):
        executer(decider_annonce, id_logement, publier)

    # ---------- Utilisateurs ----------
    def ligne_utilisateur(u):
        bloque = u["est_bloque"] == 1
        return ft.ListTile(
            title=ft.Text(f"{u['prenom']} {u['nom']}"
                          + ("  (bloqué)" if bloque else ""),
                          color=ft.Colors.RED if bloque else None),
            subtitle=ft.Text(f"{u['email']} · {u['role']}"),
            trailing=ft.TextButton(
                "Débloquer" if bloque else "Bloquer",
                on_click=lambda e, id=u["id_utilisateur"], b=not bloque: executer(changer_blocage, id, b),
            ),
        )

    # ---------- Affichage ----------
    def remplir():
        contenu.controls.clear()
        if onglet["actif"] == "annonces":
            annonces = lister_annonces_a_valider()
            contenu.controls.append(ft.Text(f"{len(annonces)} annonce(s) à valider",
                                            size=18, weight=ft.FontWeight.BOLD))
            if not annonces:
                contenu.controls.append(ft.Text("Rien à valider pour l'instant.", italic=True))
            for a in annonces:
                contenu.controls.append(carte_annonce(a))
        else:
            contenu.controls.append(ft.Text("Utilisateurs", size=18, weight=ft.FontWeight.BOLD))
            for u in lister_utilisateurs():
                contenu.controls.append(ligne_utilisateur(u))

    def executer(fonction, *arguments):
        """Lance une action, affiche l'erreur éventuelle, puis rafraîchit l'écran."""
        try:
            fonction(*arguments)
            message.value = ""
        except ValueError as erreur:
            message.value = str(erreur)
        remplir()
        message.update()
        contenu.update()

    def changer_onglet(nom):
        onglet["actif"] = nom
        # Le bouton de l'onglet actif est plein, l'autre est vide
        ligne_onglets.controls = (
            [ft.FilledButton("Annonces", icon=ft.Icons.HOME_WORK,
                             on_click=lambda e: changer_onglet("annonces")),
             ft.OutlinedButton("Utilisateurs", icon=ft.Icons.PEOPLE,
                               on_click=lambda e: changer_onglet("utilisateurs"))]
            if nom == "annonces" else
            [ft.OutlinedButton("Annonces", icon=ft.Icons.HOME_WORK,
                               on_click=lambda e: changer_onglet("annonces")),
             ft.FilledButton("Utilisateurs", icon=ft.Icons.PEOPLE,
                             on_click=lambda e: changer_onglet("utilisateurs"))]
        )
        message.value = ""
        remplir()
        ligne_onglets.update()
        message.update()
        contenu.update()

    ligne_onglets = ft.Row(controls=[bouton_annonces, bouton_utilisateurs])
    remplir()

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("Administration", size=24, weight=ft.FontWeight.BOLD,
                            color="#0B6E69", expand=True),
                    ft.TextButton("Se déconnecter", on_click=lambda e: afficher("connexion")),
                ],
            ),
            ligne_onglets,
            message,
            contenu,
        ],
    )