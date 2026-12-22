import os
from typing import Optional
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


class AIClassifier:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("ERROR: GOOGLE_API_KEY is missing from .env")

        self.client = genai.Client(api_key=api_key)
        self.model_id = "gemini-2.5-flash"
        self.generation_config = types.GenerateContentConfig(
            temperature=0.0,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )

        self.valid_categories = [
            "Source_Code",
            "Invoice",
            "Contract",
            "Resume_CV",
            "Documentation_Technical",
            "Meeting_Minutes",
            "Unclassified",
        ]

    def _match_category(self, raw_text: str) -> str:
        result = raw_text.strip().replace("*", "").replace("`", "")
        for cat in self.valid_categories:
            if cat.lower() in result.lower():
                return cat
        return "Unclassified"

    def classify_image(
        self, image_bytes: bytes, mime_type: str = "image/jpeg"
    ) -> Optional[str]:
        if not image_bytes:
            return "Unclassified"

        prompt = (
            f"Classify this document or screenshot into exactly one of these categories: "
            f"{self.valid_categories}. Respond ONLY with the category name, "
            f"without any additional text or formatting."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt,
                ],
                config=self.generation_config,
            )
            return self._match_category(response.text or "")
        except Exception as e:
            print(f"AI Vision Error ({self.model_id}): {e}")
            return None

    def classify(self, text: str) -> str:
        text_content = text.strip()

        if not text_content or len(text_content) < 15:
            return "Unclassified"

        lower_text = text_content.lower()
        cv_keywords = ["education", "experience", "work history", "skills", "projects"]
        if sum(1 for word in cv_keywords if word in lower_text) >= 2:
            return "Resume_CV"

        prompt = (
            f"Classify the following text into exactly one of these categories: "
            f"{self.valid_categories}. Respond ONLY with the category name, "
            f"without any additional text or formatting. Text: {text_content[:3000]}"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=self.generation_config,
            )
            return self._match_category(response.text or "")
        except Exception as e:
            print(f"AI Error ({self.model_id}): {e}")
            return "Unclassified"
