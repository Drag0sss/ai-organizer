import os
import threading
import flet as ft
from services.file_monitor import FolderMonitor


def main(page: ft.Page):
    page.title = "AI Smart Organizer"
    page.padding = 20

    state = {"monitor": None}

    log_list = ft.ListView(expand=True, spacing=5, auto_scroll=True)
    status_text = ft.Text("Status: Stopped", color="orange")
    folder_text = ft.Text("No folder selected", italic=True)

    def logger(message):
        log_list.controls.append(ft.Text(str(message), size=12))
        page.update()

    def on_folder_result(e):
        if e.path:
            if state["monitor"]:
                try:
                    state["monitor"].stop()
                except Exception as ex:
                    logger(f"Error stopping monitor: {ex}")

            folder_text.value = f"Folder: {e.path}"
            status_text.value = "Status: ACTIVE"
            status_text.color = "green"

            state["monitor"] = FolderMonitor(e.path, logger)
            threading.Thread(target=state["monitor"].start, daemon=True).start()

            logger(f"Monitoring started on: {e.path}")
            page.update()

    file_picker = ft.FilePicker()
    file_picker.on_result = on_folder_result
    page.overlay.append(file_picker)

    def stop_monitoring(e):
        if state["monitor"]:
            try:
                state["monitor"].stop()
                state["monitor"] = None
                status_text.value = "Status: Stopped"
                status_text.color = "orange"
                logger("Monitoring stopped")
                page.update()
            except Exception as ex:
                logger(f"Error stopping monitor: {ex}")

    page.add(
        ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "AI Smart Organizer",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Automated document classification with Gemini & OCR",
                        size=14,
                        color="grey",
                    ),
                ]
            ),
            padding=ft.Padding(top=0, right=0, bottom=20, left=0),
        ),
        ft.Row(
            [
                ft.ElevatedButton(
                    "Select Folder",
                    on_click=lambda _: file_picker.get_directory_path(),
                    icon=ft.Icons.FOLDER,
                ),
                ft.ElevatedButton(
                    "Stop",
                    on_click=stop_monitoring,
                    icon=ft.Icons.STOP_CIRCLE,
                ),
            ],
            spacing=10,
        ),
        folder_text,
        ft.Divider(height=20),
        ft.Row(
            [
                ft.Text("Activity Log:", weight=ft.FontWeight.BOLD),
                status_text,
            ],
            spacing=10,
        ),
        ft.Container(
            content=log_list,
            expand=True,
            border=ft.border.all(1, ft.Colors.GREY_400),
            border_radius=5,
            padding=10,
            bgcolor=(
                ft.Colors.GREY_900
                if page.theme_mode == ft.ThemeMode.DARK
                else ft.Colors.GREY_100
            ),
        ),
    )


if __name__ == "__main__":
    os.makedirs("organized_files", exist_ok=True)
    ft.app(main)
