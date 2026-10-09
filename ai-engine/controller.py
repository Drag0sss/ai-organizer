import os
from processors.image_processor import ImageProcessor
from processors.pdf_processor import PDFProcessor
from services.ai_classifier import AIClassifier

class DocumentController:
    def __init__(self):
        self.classifier = AIClassifier()
        self.processors = {
            '.png': ImageProcessor(),
            '.jpg': ImageProcessor(),
            '.jpeg': ImageProcessor(),
            '.pdf': PDFProcessor()
        }

    def process_file(self, file_path: str):
        _, ext = os.path.splitext(file_path)
        processor = self.processors.get(ext.lower())
        
        if not processor:
            return "Unsupported_Format"

        text = processor.extract_text(file_path)
        return self.classifier.classify(text)