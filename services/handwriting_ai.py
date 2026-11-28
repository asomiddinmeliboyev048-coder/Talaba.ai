import asyncio
import re
from io import BytesIO

from PIL import Image
from google import genai
from google.genai import types

from config import settings


class HandwritingAIService:
    """Researches an academic topic, then renders reference-guided handwritten pages."""

    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")
        self.client = genai.Client(api_key=settings.gemini_api_key)

    async def research_and_write_pages(
        self,
        *,
        subject: str,
        topic: str,
        instructions: str,
        language: str,
        total_pages: int,
        work_type: str,
    ) -> tuple[list[str], list[str]]:
        prompt = f"""
You are an academic research and writing assistant for a university student.
Research the topic using Google Search grounding. Prefer university textbooks,
official educational institutions, peer-reviewed sources and reputable references.
Do not invent facts, formulas, dates, definitions, statistics or citations.
If reliable sources disagree, explain the uncertainty briefly.

Create exactly {total_pages} connected handwritten-ready pages in {language}.
Subject: {subject}
Topic / ticket / question: {topic}
Assignment type: {work_type}
Additional instructions or exact questions: {instructions or "No extra instructions"}

Requirements:
- Directly answer the exact topic and every question supplied. If a ticket contains
  several numbered questions, cover each one in order.
- Make the material suitable for a university student: accurate explanations,
  definitions, key points, examples and relevant formulas where appropriate.
- Keep continuity across pages; do not repeat the introduction on every page.
- Each page should contain approximately 110-150 words, so it can be written neatly
  by hand on an A4 sheet. Use a short heading and 2-4 compact paragraphs.
- Use plain text only. No markdown tables, no footnotes, no fabricated references.
- Output exactly this structure and nothing else:
[[PAGE 1]]
page 1 text
[[PAGE 2]]
page 2 text
... continue through [[PAGE {total_pages}]].
"""
        response = await asyncio.wait_for(
            self.client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())],
                    response_modalities=["TEXT"],
                    temperature=0.35,
                ),
            ),
            timeout=180,
        )
        generated_text = (response.text or "").strip()
        if not generated_text:
            raise RuntimeError("Research model returned empty text")

        matches = re.split(r"\[\[PAGE\s+\d+\]\]", generated_text, flags=re.IGNORECASE)
        pages = [part.strip() for part in matches if part.strip()]
        if len(pages) != total_pages:
            raise RuntimeError(
                f"Research returned {len(pages)} pages, expected {total_pages}; retry the request"
            )

        sources: list[str] = []
        try:
            metadata = response.candidates[0].grounding_metadata
            for chunk in (metadata.grounding_chunks or []):
                web = getattr(chunk, "web", None)
                uri = getattr(web, "uri", None) if web else None
                title = getattr(web, "title", None) if web else None
                if uri and uri not in sources:
                    sources.append(f"{title or uri}: {uri}")
        except (AttributeError, IndexError, TypeError):
            pass
        return pages, sources[:8]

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
            "lined": "white A4 notebook paper with subtle, perfectly straight pale-blue horizontal rules",
            "grid": "white A4 graph paper with subtle light-grey grid",
        }[paper]
        ink_description = "blue ballpoint pen ink" if ink == "blue" else "black ballpoint pen ink"
        prompt = f"""
Create ONE photorealistic, high-resolution scan of a handwritten A4 study page.
Study the attached reference photo for handwriting characteristics only:
connected cursive style, letter shapes, slant, spacing, line rhythm and pen pressure.
Do not copy any personal details or text from the reference.

Write the following content in the image. Preserve the wording, language, order,
punctuation and formulas as accurately as possible. Do not add unrelated text:

--- PAGE CONTENT ---
{text}
--- END PAGE CONTENT ---

Appearance:
- {paper_description}, portrait page, viewed straight-on like a clean document scan.
- {ink_description}; elegant, consistent, naturally human cursive handwriting.
- Clear title, orderly paragraphs, comfortable line spacing and consistent margins.
- Smooth baseline and realistic ballpoint strokes; no chaotic letter rotation or overlaps.
- Carefully render mathematical symbols and formulas.
- Show the complete sheet, all four edges, and no other objects.
- No hand, pen, desk, phone interface, watermark, printed typeface, extra labels or decorations.
- Prioritize legibility and faithful reproduction of the supplied content over artistic styling.
"""
        response = await asyncio.wait_for(
            self.client.aio.models.generate_content(
                model=settings.handwriting_image_model,
                contents=[
                    types.Part.from_text(text=prompt),
                    types.Part.from_bytes(data=reference_image, mime_type=reference_mime),
                ],
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE", "TEXT"],
                    image_config=types.ImageConfig(
                        aspect_ratio="3:4",
                        image_size="4K",
                    ),
                ),
            ),
            timeout=240,
        )
        for part in response.parts:
            if part.inline_data:
                generated = part.as_image()
                if generated is None:
                    continue
                image = generated.convert("RGB")
                # Crop the 3:4 generated canvas to A4's portrait ratio without upscaling.
                width, height = image.size
                a4_ratio = 210 / 297
                target_width = min(width, round(height * a4_ratio))
                left = max(0, (width - target_width) // 2)
                image = image.crop((left, 0, left + target_width, height))
                output = BytesIO()
                image.save(output, format="JPEG", quality=95, optimize=True, dpi=(300, 300))
                return output.getvalue()
        raise RuntimeError("Gemini image model did not return an image")
