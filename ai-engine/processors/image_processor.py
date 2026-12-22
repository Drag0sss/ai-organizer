import cv2
import numpy as np
from .base_processor import FileProcessor


class ImageProcessor(FileProcessor):
    def __init__(self, languages=None, gpu=False):
        self.languages = languages or ["en", "ro"]
        self.gpu = gpu
        self._reader = None

    @property
    def reader(self):
        if self._reader is None:
            import easyocr

            self._reader = easyocr.Reader(self.languages, gpu=self.gpu)
        return self._reader

    def extract_text(self, file_path: str) -> str:
        with open(file_path, "rb") as f:
            img_array = np.frombuffer(f.read(), np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if img is None:
            return ""
        results = self.reader.readtext(img, detail=0)
        return " ".join(results)
