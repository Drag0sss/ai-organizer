import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

try:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Respond with 'Online' to confirm API connectivity.",
    )
    print(f"SUCCESS: {response.text}")
except Exception as e:
    print(f"API call error: {e}")
