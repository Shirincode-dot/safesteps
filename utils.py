import json
import os
import base64
import requests
from dotenv import load_dotenv
from prompt import SYSTEM_PROMPT

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")


# ── Convert image to base64 ─────────────────────────────
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


# ── Main function ───────────────────────────────────────
def analyze_emergency(image_path: str, user_description: str) -> dict:

    base64_image = encode_image(image_path)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "google/gemma-3-27b-it",
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f'Emergency situation: "{user_description}"'
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
    }

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=payload
    )

    result = response.json()

    # ── ERROR HANDLING (VERY IMPORTANT) ──────────────────
    if "choices" not in result:
        raise Exception(f"API Error: {result}")

    raw_text = result["choices"][0]["message"]["content"]

    # ── CLEAN JSON OUTPUT ────────────────────────────────
    raw_text = raw_text.strip()

    if "```" in raw_text:
        parts = raw_text.split("```")
        raw_text = parts[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]

    try:
        return json.loads(raw_text.strip())
    except json.JSONDecodeError:
        raise Exception(f"Failed to parse JSON from model output:\n{raw_text}")