import os
from processors.docx_processor import DocxProcessor
from processors.image_processor import ImageProcessor
from processors.pdf_processor import PDFProcessor
from processors.text_processor import TextProcessor
from services.ai_classifier import AIClassifier


class DocumentController:
    def __init__(self):
        self.classifier = AIClassifier()
        image_processor = ImageProcessor()
        pdf_processor = PDFProcessor()
        docx_processor = DocxProcessor()
        text_processor = TextProcessor()

        self.processors = {
            ".png": image_processor,
            ".jpg": image_processor,
            ".jpeg": image_processor,
            ".pdf": pdf_processor,
            ".docx": docx_processor,
            ".txt": text_processor,
            ".md": text_processor,
            ".py": text_processor,
            ".js": text_processor,
            ".ts": text_processor,
            ".json": text_processor,
            ".csv": text_processor,
            ".log": text_processor,
            ".c": text_processor,
            ".cpp": text_processor,
            ".h": text_processor,
            ".java": text_processor,
            ".html": text_processor,
            ".css": text_processor,
            ".sh": text_processor,
            ".sql": text_processor,
            ".xml": text_processor,
            ".yaml": text_processor,
            ".yml": text_processor,
        }

    def process_file(self, file_path: str) -> str:
        _, ext = os.path.splitext(file_path)
        processor = self.processors.get(ext.lower())

        if not processor:
            return "Unsupported_Format"

        if isinstance(processor, ImageProcessor):
            image_bytes = processor.prepare_image_bytes(file_path)
            if not image_bytes:
                return "Unclassified"
            vision_category = self.classifier.classify_image(image_bytes)
            if vision_category is not None:
                return vision_category

        text = processor.extract_text(file_path)
        return self.classifier.classify(text)
