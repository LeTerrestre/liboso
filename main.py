import flet as ft


def main(page: ft.Page):
    page.title = "Liboso"
    page.window.width = 400    # largeur d'un téléphone
    page.window.height = 800

    page.add(
        ft.Text("Liboso", size=32, weight=ft.FontWeight.BOLD, color="#0B6E69"),
        ft.Text("Bienvenue ! Flet fonctionne."),
    )


ft.run(main)