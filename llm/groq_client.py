import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

DEFAULT_MODEL = "llama-3.3-70b-versatile"

_client = None


def _get_client():
    """Create the Groq client on first use so the app can boot without a key."""
    global _client
    if _client is None:
        api_key = (os.getenv("GROQ_API_KEY") or "").strip()
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not set")
        _client = Groq(api_key=api_key)
    return _client


def is_configured() -> bool:
    return bool((os.getenv("GROQ_API_KEY") or "").strip())


def generate(prompt, model=DEFAULT_MODEL):
    response = _get_client().chat.completions.create(
        model=model or DEFAULT_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return (
        response
        .choices[0]
        .message
        .content
    )
