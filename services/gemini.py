from google import genai

from config import settings


class GeminiService:
    """Small async wrapper around the Google Gemini Developer API."""

    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        self.client = genai.Client(api_key=settings.gemini_api_key)

    async def generate_text(self, prompt: str) -> str:
        response = await self.client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )
        text = response.text
        if not text:
            raise RuntimeError("Gemini returned an empty response")
        return text.strip()
