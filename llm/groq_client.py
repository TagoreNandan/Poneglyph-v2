import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Groq retires models over time; override these in the environment when it does.
# List the models your key can use: GET https://api.groq.com/openai/v1/models
DEFAULT_MODEL = (os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b").strip()
FALLBACK_MODEL = (os.getenv("GROQ_FALLBACK_MODEL") or "openai/gpt-oss-20b").strip()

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
    model = model or DEFAULT_MODEL
    extra = {}
    if model.startswith("openai/gpt-oss"):
        # Reasoning models: keep thinking short so output stays within
        # free-tier token limits.
        extra["reasoning_effort"] = "low"
    response = _get_client().chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        **extra
    )

    return (
        response
        .choices[0]
        .message
        .content
    )
