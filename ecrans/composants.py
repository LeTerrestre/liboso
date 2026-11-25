"""Petits éléments d'interface réutilisés dans plusieurs écrans."""

import flet as ft

# Libellé et couleur des statuts de demande (RG14) et d'annonce (RG8).
# Couleurs foncées (_700 / _800) : le texte blanc reste lisible (accessibilité).
STATUTS = {
    "en_attente": ("En attente", ft.Colors.ORANGE_800),
    "acceptee": ("Acceptée", ft.Colors.GREEN_700),
    "refusee": ("Refusée", ft.Colors.RED_700),
    "annulee": ("Annulée", ft.Colors.GREY_700),
    "publiee": ("Publiée", ft.Colors.GREEN_700),
    "rejetee": ("Rejetée", ft.Colors.RED_700),
    "retiree": ("Retirée", ft.Colors.GREY_700),
}


def badge(statut):
    """Pastille de couleur avec le libellé d'un statut."""
    libelle, couleur = STATUTS[statut]
    return ft.Container(
        content=ft.Text(libelle, color=ft.Colors.WHITE, size=12, weight=ft.FontWeight.BOLD),
        bgcolor=couleur,
        border_radius=12,
        padding=ft.Padding(left=10, right=10, top=4, bottom=4),
    )


def format_date(iso):
    """'2027-01-15' -> '15/01/2027'"""
    annee, mois, jour = iso[:10].split("-")
    return f"{jour}/{mois}/{annee}"