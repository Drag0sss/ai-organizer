import flet as ft
import os
import threading
from services.file_monitor import FolderMonitor

def main(page: ft.Page):
    page.title = "AI Smart Organizer"
    page.padding = 20
    
    state = {"monitor": None}

    # --- Elemente UI ---
    log_list = ft.ListView(expand=True, spacing=5, auto_scroll=True)
    status_text = ft.Text("Status: Oprit", color="orange")
    folder_text = ft.Text("Niciun folder selectat", italic=True)

    def logger(message):
        log_list.controls.append(
            ft.Text(str(message), size=12)
        )
        page.update()

    def on_folder_result(e):
        if e.path:
            if state["monitor"]:
                try:
                    state["monitor"].stop()
                except Exception as ex:
                    logger(f"Eroare la oprire monitor: {ex}")
            
            folder_text.value = f"Folder: {e.path}"
            status_text.value = "Status: ACTIV"
            status_text.color = "green"
            
            state["monitor"] = FolderMonitor(e.path, logger)
            threading.Thread(target=state["monitor"].start, daemon=True).start()
            
            logger(f"✓ Monitorizare pornită pe: {e.path}")
            page.update()

    # FilePicker - setăm on_result DUPĂ creare
    file_picker = ft.FilePicker()
    file_picker.on_result = on_folder_result
    page.overlay.append(file_picker)

    def stop_monitoring(e):
        if state["monitor"]:
            try:
                state["monitor"].stop()
                status_text.value = "Status: Oprit"
                status_text.color = "orange"
                logger("Monitorizare oprită")
                page.update()
            except Exception as ex:
                logger(f"Eroare la oprire: {ex}")

    # --- Layout ---
    page.add(
        ft.Container(
            content=ft.Column([
                ft.Text("🤖 Gemini File Organizer", 
                       size=28, 
                       weight=ft.FontWeight.BOLD),
                ft.Text("Organizare automată cu AI", 
                       size=14, 
                       color="grey"),
            ]),
            padding=ft.Padding(top=0, right=0, bottom=20, left=0)
        ),
        
        ft.Row([
            ft.ElevatedButton(
                "📁 Alege Folder", 
                on_click=lambda _: file_picker.get_directory_path(),
                icon=ft.icons.FOLDER
            ),
            ft.ElevatedButton(
                "⏹ Stop", 
                on_click=stop_monitoring,
                icon=ft.icons.STOP_CIRCLE,
                disabled=False
            ),
        ], spacing=10),
        
        folder_text,
        
        ft.Divider(height=20),
        
        ft.Row([
            ft.Text("📋 Jurnal Activitate:", weight=ft.FontWeight.BOLD),
            status_text
        ], spacing=10),
        
        ft.Container(
            content=log_list,
            expand=True,
            border=ft.border.all(1, ft.colors.GREY_400),
            border_radius=5,
            padding=10,
            bgcolor=ft.colors.GREY_900 if page.theme_mode == ft.ThemeMode.DARK else ft.colors.GREY_100
        )
    )

if __name__ == "__main__":
    # Creare director pentru fișiere organizate
    if not os.path.exists("organized_files"):
        os.makedirs("organized_files")
    
    ft.app(main)