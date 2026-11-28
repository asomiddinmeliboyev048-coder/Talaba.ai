import asyncio
from io import BytesIO

from PIL import Image
from google import genai
from google.genai import types

from config import settings
from services.gemini import GeminiService


class HandwritingAIService:
    """Creates clean, reference-guided handwritten page images with Gemini."""

    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.text_service = GeminiService()

    async def generate_page_text(
        self,
        *,
        subject: str,
        topic: str,
        instructions: str,
        language: str,
        page: int,
        total_pages: int,
        work_type: str,
    ) -> str:
        prompt = (
            "Write accurate, useful academic study material in the requested language. "
            "Do not invent citations or claim unsupported facts. "
            f"Language: {language}. Subject: {subject}. Topic: {topic}. "
            f"Task type: {work_type}. Additional instructions/questions: {instructions or 'None'}. "
            f"Create page {page} of {total_pages}. "
            "Return only the content that should appear on this page, with a short heading, "
            "well-structured paragraphs and formulas where relevant. "
            "Keep it concise enough to be handwritten legibly on one A4 page "
            "(roughly 120-170 words). Do not add page numbers or markdown tables."
        )
        return await self.text_service.generate_text(prompt)

    async def generate_handwritten_page(
        self,
        *,
        text: str,
        reference_image: bytes,
        reference_mime: str,
        ink: str,
        paper: str,
    ) -> bytes:
        paper_description = {
            "plain": "clean white unruled A4 paper",
            "lined": "white A4 notebook paper with very subtle, straight pale-blue horizontal rules",
            "grid": "white A4 graph paper with very subtle light-grey grid",
        }[paper]
        ink_description = "blue ballpoint pen ink" if ink == "blue" else "black ballpoint pen ink"
        prompt = f"""
Create ONE photorealistic, high-resolution scan-like image of a handwritten A4 study page.
Use the attached reference photo ONLY to understand the general handwriting style:
letter slant, connected cursive character, stroke thickness, spacing and natural pen rhythm.
Do not copy names, personal details, or the reference's actual text.

Write the following exact text, preserving its language, spelling, punctuation, formulas
and paragraph order. Do not summarize, paraphrase, add, omit, or invent any words:

--- BEGIN EXACT PAGE TEXT ---
{text}
--- END EXACT PAGE TEXT ---

Visual requirements:
- {paper_description}; portrait A4 page, photographed or scanned straight-on.
- {ink_description}, elegant, consistent, naturally human cursive handwriting.
- Neat baseline, even margins, readable spacing, clear paragraph breaks and headings.
- Natural ballpoint pressure variation, but no messy overlaps, random letter rotation or chaotic layout.
- Formulas and symbols must be carefully legible.
- The page fills most of the frame; show the complete sheet and all four edges.
- No hands, pens, desk, phone UI, shadows, watermarks, printed fonts, typed text,
  decorative graphics, extra labels or text outside the page.
- Text must be dark and crisp enough to read. Accuracy is more important than decoration.
"""
        response = await asyncio.wait_for(
            self.client.aio.models.generate_content(
                model=settings.handwriting_image_model,
                contents=[
                    types.Part.from_text(text=prompt),
                    types.Part.from_bytes(data=reference_image, mime_type=reference_mime),
                ],
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                    image_config=types.ImageConfig(aspect_ratio="3:4"),
                ),
            ),
            timeout=180,
        )
        for part in response.parts:
            if part.inline_data:
                generated = part.as_image()
                if generated is None:
                    continue
                # Upscale to a portrait A4 canvas with a 4K long edge.
                source = generated.convert("RGB")
                target_w, target_h = 2715, 3840
                scale = max(target_w / source.width, target_h / source.height)
                resized = source.resize(
                    (round(source.width * scale), round(source.height * scale)),
                    Image.Resampling.LANCZOS,
                )
                left = max(0, (resized.width - target_w) // 2)
                top = max(0, (resized.height - target_h) // 2)
                page = resized.crop((left, top, left + target_w, top + target_h))
                output = BytesIO()
                page.save(output, format="JPEG", quality=94, optimize=True, dpi=(300, 300))
                return output.getvalue()
        raise RuntimeError("Gemini image model did not return an image")
