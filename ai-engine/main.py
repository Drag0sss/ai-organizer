import os
import threading
from datetime import datetime
import flet as ft
from services.file_monitor import FolderMonitor


def main(page: ft.Page):
    page.title = "AI Smart Organizer"
    page.padding = 24
    page.window.width = 900
    page.window.height = 640

    state = {"monitor": None}
    file_picker = ft.FilePicker()

    log_list = ft.ListView(expand=True, spacing=6, auto_scroll=True)
    status_text = ft.Text(
        "Status: Stopped", color=ft.Colors.ORANGE_400, weight=ft.FontWeight.W_600
    )
    folder_text = ft.Text(
        "No folder selected", italic=True, color=ft.Colors.ON_SURFACE_VARIANT
    )

    def logger(message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_list.controls.append(
            ft.Text(f"[{timestamp}] {message}", size=13, font_family="Consolas")
        )
        page.update()

    def start_monitor(path):
        if state["monitor"]:
            try:
                state["monitor"].stop()
            except Exception as ex:
                logger(f"Error stopping monitor: {ex}")

        try:
            monitor = FolderMonitor(path, logger)
            monitor.start()
            state["monitor"] = monitor
            organize_button.disabled = False
            page.update()
        except Exception as ex:
            status_text.value = "Status: Error"
            status_text.color = ft.Colors.RED_400
            stop_button.disabled = True
            organize_button.disabled = True
            logger(f"Failed to start monitor: {ex}")
            page.update()

    async def select_folder(e):
        selected_path = await file_picker.get_directory_path(
            dialog_title="Select folder to monitor"
        )
        if not selected_path:
            return

        folder_text.value = f"Folder: {selected_path}"
        status_text.value = "Status: ACTIVE"
        status_text.color = ft.Colors.GREEN_400
        stop_button.disabled = False
        page.update()

        threading.Thread(target=start_monitor, args=(selected_path,), daemon=True).start()

    def organize_existing(e):
        monitor = state["monitor"]
        if not monitor:
            return

        def run_batch():
            organize_button.disabled = True
            page.update()
            try:
                monitor.organize_existing()
            finally:
                organize_button.disabled = state["monitor"] is None
                page.update()

        threading.Thread(target=run_batch, daemon=True).start()

    def stop_monitoring(e):
        if state["monitor"]:
            try:
                state["monitor"].stop()
                state["monitor"] = None
                status_text.value = "Status: Stopped"
                status_text.color = ft.Colors.ORANGE_400
                stop_button.disabled = True
                organize_button.disabled = True
                logger("Monitoring stopped")
                page.update()
            except Exception as ex:
                logger(f"Error stopping monitor: {ex}")

    select_button = ft.Button(
        content="Select Folder",
        icon=ft.Icons.FOLDER_OPEN,
        on_click=select_folder,
    )
    organize_button = ft.Button(
        content="Organize Existing",
        icon=ft.Icons.AUTO_FIX_HIGH,
        on_click=organize_existing,
        disabled=True,
    )
    stop_button = ft.Button(
        content="Stop",
        icon=ft.Icons.STOP_CIRCLE,
        on_click=stop_monitoring,
        disabled=True,
    )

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
                        "Automated document classification with Gemini 2.5 Flash & EasyOCR",
                        size=14,
                        color=ft.Colors.ON_SURFACE_VARIANT,
                    ),
                ],
                spacing=4,
            ),
            padding=ft.Padding.only(bottom=16),
        ),
        ft.Row([select_button, organize_button, stop_button], spacing=12),
        ft.Container(content=folder_text, padding=ft.Padding.only(top=8, bottom=4)),
        ft.Divider(height=20),
        ft.Row(
            [
                ft.Text("Activity Log", size=15, weight=ft.FontWeight.BOLD),
                status_text,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        ft.Container(
            content=log_list,
            expand=True,
            border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
            border_radius=8,
            padding=14,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        ),
    )


if __name__ == "__main__":
    os.makedirs("organized_files", exist_ok=True)
    ft.run(main)
