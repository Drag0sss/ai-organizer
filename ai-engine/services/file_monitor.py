import os
import shutil
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from services.ai_classifier import AIClassifier

class FileHandler(FileSystemEventHandler):
    def __init__(self, classifier, log_callback):
        self.classifier = classifier
        self.log_callback = log_callback # Trimite mesaje către interfață

    def on_created(self, event):
        if event.is_directory:
            return
        
        file_path = event.src_path
        time.sleep(2) # Așteptăm stabilizarea fișierului
        
        if not os.path.exists(file_path):
            return

        if os.path.getsize(file_path) == 0:
            time.sleep(1)

        file_name = os.path.basename(file_path)
        self.log_callback(f"🔍 Procesez: {file_name}")
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(2000).strip()
            
            if len(content) < 10:
                self.log_callback(f"⚠️ Fișierul {file_name} este prea mic/gol.")
                return

            category = self.classifier.classify(content)
            self.log_callback(f"🏷️ Categorie AI: {category}")
            
            self.move_file(file_path, category)
        except Exception as e:
            self.log_callback(f"❌ Eroare: {e}")

    def move_file(self, src_path, category):
        # Mutăm fișierele într-un folder 'organized' lângă aplicație
        base_dir = os.getcwd()
        dest_dir = os.path.join(base_dir, "organized_files", category)
        
        if not os.path.exists(dest_dir):
            os.makedirs(dest_dir)
            
        dest_path = os.path.join(dest_dir, os.path.basename(src_path))
        
        if os.path.exists(src_path):
            shutil.move(src_path, dest_path)
            self.log_callback(f"✅ Mutat în folderul {category}")

class FolderMonitor:
    def __init__(self, path_to_watch, log_callback):
        self.path_to_watch = os.path.abspath(path_to_watch)
        self.log_callback = log_callback
        self.classifier = AIClassifier()
        # Pasăm log_callback către handler
        self.event_handler = FileHandler(self.classifier, self.log_callback)
        self.observer = Observer()

    def start(self):
        self.observer.schedule(self.event_handler, self.path_to_watch, recursive=False)
        self.observer.start()
        self.log_callback(f"🚀 Monitorizare pornită pe: {self.path_to_watch}")
        
    def stop(self):
        self.observer.stop()
        self.observer.join()