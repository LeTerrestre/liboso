"""Petits éléments d'interface réutilisés dans plusieurs écrans."""

import flet as ft

# Libellé et couleur des statuts de demande (RG14) et d'annonce (RG8)
STATUTS = {
    "en_attente": ("En attente", ft.Colors.ORANGE),
    "acceptee": ("Acceptée", ft.Colors.GREEN),
    "refusee": ("Refusée", ft.Colors.RED),
    "annulee": ("Annulée", ft.Colors.GREY),
    "publiee": ("Publiée", ft.Colors.GREEN),
    "rejetee": ("Rejetée", ft.Colors.RED),
    "retiree": ("Retirée", ft.Colors.GREY),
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