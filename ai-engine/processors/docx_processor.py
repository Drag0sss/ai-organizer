import zipfile
import xml.etree.ElementTree as ET
from .base_processor import FileProcessor


class DocxProcessor(FileProcessor):
    def extract_text(self, file_path: str) -> str:
        with zipfile.ZipFile(file_path, "r") as archive:
            if "word/document.xml" not in archive.namelist():
                return ""
            xml_content = archive.read("word/document.xml")

        root = ET.fromstring(xml_content)
        namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = []

        for paragraph in root.findall(".//w:p", namespace):
            texts = [node.text for node in paragraph.findall(".//w:t", namespace) if node.text]
            if texts:
                paragraphs.append("".join(texts))

        return "\n".join(paragraphs)
