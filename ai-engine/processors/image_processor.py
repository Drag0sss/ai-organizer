import cv2
import numpy as np
from .base_processor import FileProcessor


class ImageProcessor(FileProcessor):
    def __init__(self, languages=None, gpu=None, max_dim=1280):
        self.languages = languages or ["en", "ro"]
        self.gpu = gpu
        self.max_dim = max_dim
        self._reader = None

    @property
    def reader(self):
        if self._reader is None:
            import easyocr
            import torch

            use_gpu = torch.cuda.is_available() if self.gpu is None else self.gpu
            self._reader = easyocr.Reader(self.languages, gpu=use_gpu)
        return self._reader

    def _load_resized(self, file_path: str, flags: int):
        with open(file_path, "rb") as f:
            img_array = np.frombuffer(f.read(), np.uint8)
        img = cv2.imdecode(img_array, flags)
        if img is None:
            return None

        h, w = img.shape[:2]
        scale = min(1.0, self.max_dim / max(h, w))
        if scale < 1.0:
            img = cv2.resize(
                img,
                (int(w * scale), int(h * scale)),
                interpolation=cv2.INTER_AREA,
            )
        return img

    def prepare_image_bytes(self, file_path: str, quality: int = 80) -> bytes:
        img = self._load_resized(file_path, cv2.IMREAD_COLOR)
        if img is None:
            return b""
        success, encoded = cv2.imencode(
            ".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        )
        return encoded.tobytes() if success else b""

    def extract_text(self, file_path: str) -> str:
        img = self._load_resized(file_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return ""
        results = self.reader.readtext(
            img,
            detail=0,
            canvas_size=self.max_dim,
            mag_ratio=1.0,
            paragraph=True,
        )
        return " ".join(results)
