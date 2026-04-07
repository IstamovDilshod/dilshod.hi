import json
from django.conf import settings
from google import genai
from google.genai import types


def extract_words_with_ai(text: str):
    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    prompt = f"""
You are an IELTS vocabulary extraction assistant.

Task:
Extract 5 to 10 useful IELTS vocabulary words from the text.

Rules:
- Return only JSON.
- Each item must contain:
  word, meaning, example, category, level, synonym, pronunciation
- meaning must be in Uzbek.
- category must be one of:
  Education, Health, Technology, Travel, Work, Environment
- level must be one of:
  easy, medium, hard
- example must be simple natural English.
- synonym can be empty string if not available.
- pronunciation can be empty string if not available.
- no duplicate words.

Text:
{text}
"""

    schema = {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "word": {"type": "string"},
                "meaning": {"type": "string"},
                "example": {"type": "string"},
                "category": {
                    "type": "string",
                    "enum": ["Education", "Health", "Technology", "Travel", "Work", "Environment"]
                },
                "level": {
                    "type": "string",
                    "enum": ["easy", "medium", "hard"]
                },
                "synonym": {"type": "string"},
                "pronunciation": {"type": "string"}
            },
            "required": [
                "word",
                "meaning",
                "example",
                "category",
                "level",
                "synonym",
                "pronunciation"
            ]
        }
    }

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.3,
        ),
    )

    return json.loads(response.text)