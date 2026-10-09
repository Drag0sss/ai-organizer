import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

try:
    # Folosim exact numele care a aparut in lista ta de succes
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents="Salut! Acum ca te-am gasit, zi-mi 'Suntem online!'"
    )
    print(f"✅ SUCCES: {response.text}")
except Exception as e:
    print(f"❌ Eroare la apel: {e}")