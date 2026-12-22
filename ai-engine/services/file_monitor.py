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

    def _wait_for_file_ready(self, file_path, timeout=5.0, interval=0.25):
        deadline = time.time() + timeout
        last_size = -1

        while time.time() < deadline:
            if not os.path.exists(file_path):
                return False
            try:
                current_size = os.path.getsize(file_path)
            except OSError:
                time.sleep(interval)
                continue

            if current_size > 0 and current_size == last_size:
                return True

            last_size = current_size
            time.sleep(interval)

        return os.path.exists(file_path) and os.path.getsize(file_path) > 0

    def process_path(self, file_path):
        if not os.path.isfile(file_path):
            return

        file_name = os.path.basename(file_path)
        if file_name in ("Thumbs.db", ".DS_Store") or file_name.startswith("."):
            return

        self.log_callback(f"Processing: {file_name}")
        started_at = time.time()

        try:
            category = self.controller.process_file(file_path)
            elapsed = time.time() - started_at
            self.log_callback(f"AI Category: {category} ({elapsed:.1f}s)")
            self.move_file(file_path, category)
        except Exception as e:
            self.log_callback(f"Error ({file_name}): {e}")

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = event.src_path
        if not self._wait_for_file_ready(file_path):
            return

        self.process_path(file_path)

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

    def organize_existing(self):
        entries = [
            os.path.join(self.path_to_watch, name)
            for name in os.listdir(self.path_to_watch)
        ]
        files = [path for path in entries if os.path.isfile(path)]
        if not files:
            self.log_callback("No existing files to organize.")
            return

        self.log_callback(f"Organizing {len(files)} existing file(s)...")
        for file_path in files:
            self.event_handler.process_path(file_path)

    def stop(self):
        self.observer.stop()
        self.observer.join()
