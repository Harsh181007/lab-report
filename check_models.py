# check_models.py

from google import genai
from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY)

print("\nAvailable Models:\n")

try:
    models = client.models.list()

    for m in models:
        print(m.name)

except Exception as e:
    print("Error fetching models:", e)