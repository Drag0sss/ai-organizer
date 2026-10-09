import os
from google import genai  # Folosim noul SDK
from dotenv import load_dotenv

load_dotenv()

class AIClassifier:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("⚠️ EROARE: GOOGLE_API_KEY lipseste din .env")
        
        self.client = genai.Client(api_key=api_key)
        
        self.model_id = "gemini-2.5-flash"
        
        self.valid_categories = [
            "Source_Code", "Invoice", "Contract", "Resume_CV", 
            "Documentation_Technical", "Meeting_Minutes", "Unclassified"
        ]

    def classify(self, text: str) -> str:
        text_content = text.strip()
        
        if not text_content or len(text_content) < 15:
            return "Unclassified"
        
        cv_keywords = ["education", "experience", "work history", "skills", "projects"]
        if any(word in text_content.lower() for word in cv_keywords):
            return "Resume_CV"

        prompt = f"Categorizeaza acest text in una din categoriile: {self.valid_categories}. Raspunde DOAR cu numele categoriei, fara alte cuvinte. Text: {text_content[:3000]}"

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt
            )
            
            result = response.text.strip().replace("*", "").replace("`", "")

            for cat in self.valid_categories:
                if cat.lower() in result.lower():
                    return cat
            
            return "Unclassified"
            
        except Exception as e:
            print(f"❌ AI Error ({self.model_id}): {e}")
            return "Unclassified"