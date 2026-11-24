"""Écrans 03 et 04 : accueil avec recherche (ville, durée, budget)."""

import flet as ft

from services.db import lister_villes, rechercher_logements


def ecran_accueil(afficher, utilisateur):
    """Affiche les critères de recherche et la liste des logements trouvés."""

    # --- Critères de recherche ---
    choix_ville = ft.Dropdown(
        label="Ville",
        value="",
        expand=True,
        options=[ft.DropdownOption(key="", text="Toutes")]
        + [ft.DropdownOption(key=str(v["id_ville"]), text=v["nom_ville"]) for v in lister_villes()],
    )
    choix_duree = ft.Dropdown(
        label="Durée",
        value="",
        expand=True,
        options=[ft.DropdownOption(key="", text="Toutes")]
        + [ft.DropdownOption(key=str(n), text=f"{n} mois") for n in (6, 8, 10, 12)],
    )
    champ_budget = ft.TextField(
        label="Budget maximum (€ / mois)",
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    message = ft.Text("", color=ft.Colors.RED)
    nombre_resultats = ft.Text("")
    liste = ft.Column(spacing=4)

    def rechercher(e=None):
        # Lecture des critères : une valeur vide veut dire "pas de filtre"
        id_ville = int(choix_ville.value) if choix_ville.value else None
        nb_mois = int(choix_duree.value) if choix_duree.value else None

        loyer_max = None
        if champ_budget.value and champ_budget.value.strip():
            try:
                loyer_max = float(champ_budget.value.replace(",", "."))
            except ValueError:
                message.value = "Le budget doit être un nombre."
                if e is not None:
                    message.update()
                return
        message.value = ""

        logements = rechercher_logements(id_ville, nb_mois, loyer_max)

        liste.controls.clear()
        for logement in logements:
            liste.controls.append(
                ft.ListTile(
                    title=ft.Text(logement["titre"]),
                    subtitle=ft.Text(
                        f"{logement['nom_ville']} · {logement['type_logement']} · "
                        f"{logement['loyer_mensuel']:.0f} € / mois"
                    ),
                    trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT),
                    # id=... fige la valeur de l'id pour chaque ligne de la boucle
                    on_click=lambda e, id=logement["id_logement"]: afficher("fiche", id_logement=id),
                )
            )
        if logements:
            nombre_resultats.value = f"{len(logements)} logement(s) trouvé(s)"
        else:
            nombre_resultats.value = "Aucun logement ne correspond à ta recherche."

        # Au premier affichage (e = None), la page n'est pas encore dessinée
        if e is not None:
            message.update()
            nombre_resultats.update()
            liste.update()

    rechercher()   # première recherche : tous les logements publiés

    return ft.Column(
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(f"Bonjour {utilisateur['prenom']} !", size=24, weight=ft.FontWeight.BOLD, expand=True),
                    ft.TextButton("Se déconnecter", on_click=lambda e: afficher("connexion")),
                ],
            ),
            ft.OutlinedButton(
                "Mes demandes",
                icon=ft.Icons.LIST_ALT,
                visible=utilisateur["role"] == "etudiant",
                on_click=lambda e: afficher("mes_demandes"),
            ),
            ft.Text("Trouve ton logement étudiant"),
            ft.Row(controls=[choix_ville, choix_duree]),
            champ_budget,
            message,
            ft.FilledButton("Rechercher", icon=ft.Icons.SEARCH, on_click=rechercher),
            nombre_resultats,
            liste,
        ],
    )