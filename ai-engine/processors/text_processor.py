from .base_processor import FileProcessor


class TextProcessor(FileProcessor):
    def __init__(self, max_chars: int = 5000):
        self.max_chars = max_chars

    def extract_text(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read(self.max_chars)
