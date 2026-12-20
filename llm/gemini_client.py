"""Gemini client, optional.

Every agent calls `generate()` from here first. When GEMINI_API_KEY is set the
call goes to Gemini; when it is not set, or the Gemini call fails, the same
prompt is answered by Groq instead. This keeps Groq (free tier) as a complete
fallback so the app runs without any Google credentials.
"""
import logging
import os

from dotenv import load_dotenv

from llm import groq_client

load_dotenv()

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-2.5-flash"

_client = None


def is_configured() -> bool:
    return bool((os.getenv("GEMINI_API_KEY") or "").strip())


def _get_client():
    global _client
    if _client is None:
        from google import genai
        _client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", "").strip())
    return _client


def generate(prompt, model=DEFAULT_MODEL):
    if is_configured():
        try:
            response = _get_client().models.generate_content(
                model=model or DEFAULT_MODEL,
                contents=prompt
            )
            return response.text
        except Exception as e:
            logger.warning("Gemini call failed (%s). Falling back to Groq.", e)
    return groq_client.generate(prompt)
