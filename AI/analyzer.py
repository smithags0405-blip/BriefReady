import os
import json
from dotenv import load_dotenv
from google import genai

from AI.prompts import SYSTEM_PROMPT

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in .env")

client = genai.Client(api_key=api_key)


def analyze_request(client_request):
    if not client_request or not client_request.strip():
        raise ValueError("Client request cannot be empty.")

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=client_request,
        config={
            "system_instruction": SYSTEM_PROMPT,
            "response_mime_type": "application/json",
        }
    )

    result = json.loads(response.text)

    return result