import easyocr
import cv2
import numpy as np
from .base_processor import FileProcessor

class ImageProcessor(FileProcessor):
    def __init__(self):
        self.reader = easyocr.Reader(['en', 'ro'], gpu=False)

    def extract_text(self, file_path: str) -> str:
        with open(file_path, "rb") as f:
            img_array = np.frombuffer(f.read(), np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        results = self.reader.readtext(img, detail=0)
        return " ".join(results)