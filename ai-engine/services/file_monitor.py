import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from controller import DocumentController


class FileHandler(FileSystemEventHandler):
    def __init__(self, controller, log_callback):
        self.controller = controller
        self.log_callback = log_callback

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = event.src_path
        time.sleep(2)

        if not os.path.exists(file_path):
            return

        if os.path.getsize(file_path) == 0:
            time.sleep(1)

        if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
            return

        file_name = os.path.basename(file_path)
        self.log_callback(f"Processing: {file_name}")

        try:
            category = self.controller.process_file(file_path)
            self.log_callback(f"AI Category: {category}")
            self.move_file(file_path, category)
        except Exception as e:
            self.log_callback(f"Error: {e}")

    def move_file(self, src_path, category):
        base_dir = os.getcwd()
        dest_dir = os.path.join(base_dir, "organized_files", category)

        os.makedirs(dest_dir, exist_ok=True)

        file_name = os.path.basename(src_path)
        dest_path = os.path.join(dest_dir, file_name)

        if os.path.exists(dest_path):
            dest_path = os.path.join(dest_dir, f"{int(time.time() * 1000)}_{file_name}")

        if os.path.exists(src_path):
            shutil.move(src_path, dest_path)
            self.log_callback(f"Moved to folder: {category}")


class FolderMonitor:
    def __init__(self, path_to_watch, log_callback):
        self.path_to_watch = os.path.abspath(path_to_watch)
        self.log_callback = log_callback
        self.controller = DocumentController()
        self.event_handler = FileHandler(self.controller, self.log_callback)
        self.observer = Observer()

    def start(self):
        self.observer.schedule(self.event_handler, self.path_to_watch, recursive=False)
        self.observer.start()
        self.log_callback(f"Monitoring started on: {self.path_to_watch}")

    def stop(self):
        self.observer.stop()
        self.observer.join()
