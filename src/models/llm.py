import httpx

from src.core.config import settings


UNSAFE_PHRASES = [
    "depending on the schedule",
    "according to the schedule",
    "travel time",
    "minutes",
    "usually takes",
    "will stop at",
]


async def call_ollama(prompt: str) -> str:
    """
    Calls local Ollama generate API and returns plain text response.
    """
    url = f"{settings.ollama_base_url}/api/generate"

    payload = {
        "model": settings.ollama_model,
        "prompt": prompt,
        "stream": False,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        data = response.json()

    return data.get("response", "").strip()


def looks_unsafe_for_trip_response(text: str) -> bool:
    lowered = text.lower()
    return any(phrase in lowered for phrase in UNSAFE_PHRASES)