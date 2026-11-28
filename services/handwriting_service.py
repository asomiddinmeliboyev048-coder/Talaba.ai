import random
import textwrap
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1240, 1754
MARGIN_X, TOP, BOTTOM = 110, 125, 110
FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Italic.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"),
]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def _wrap(text: str, font, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines() or [""]:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and font.getlength(candidate) > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
    return lines


def _paper(draw: ImageDraw.ImageDraw, paper: str) -> None:
    if paper == "lined":
        for y in range(TOP + 30, PAGE_H - BOTTOM, 52):
            draw.line((MARGIN_X, y, PAGE_W - MARGIN_X, y), fill=(190, 211, 230), width=2)
        draw.line((MARGIN_X + 55, TOP, MARGIN_X + 55, PAGE_H - BOTTOM), fill=(225, 160, 160), width=2)
    elif paper == "grid":
        for x in range(MARGIN_X, PAGE_W - MARGIN_X, 42):
            draw.line((x, TOP, x, PAGE_H - BOTTOM), fill=(220, 225, 232), width=1)
        for y in range(TOP, PAGE_H - BOTTOM, 42):
            draw.line((MARGIN_X, y, PAGE_W - MARGIN_X, y), fill=(220, 225, 232), width=1)


def _draw_realistic(image: Image.Image, line: str, y: int, font, ink: tuple[int, int, int], rng: random.Random) -> None:
    x = MARGIN_X + 70
    draw = ImageDraw.Draw(image)
    for char in line:
        if char == " ":
            x += int(font.getlength(" ") * rng.uniform(0.85, 1.25))
            continue
        box = font.getbbox(char)
        glyph_w = max(2, box[2] - box[0] + 10)
        glyph_h = max(2, box[3] - box[1] + 12)
        glyph = Image.new("RGBA", (glyph_w, glyph_h), (255, 255, 255, 0))
        ImageDraw.Draw(glyph).text((5 - box[0], 4 - box[1]), char, font=font, fill=ink + (255,))
        glyph = glyph.rotate(rng.uniform(-2.2, 2.2), resample=Image.Resampling.BICUBIC, expand=True)
        image.paste(glyph, (x, y + rng.randint(-4, 4)), glyph)
        x += int(font.getlength(char) * rng.uniform(0.92, 1.12) + rng.uniform(-1, 2))


def build_handwriting_pdf(
    text: str,
    style: str = "realistic",
    paper: str = "lined",
    ink: str = "blue",
    seed: int | None = None,
) -> bytes:
    if style not in {"normal", "realistic"}:
        raise ValueError("style must be normal or realistic")
    if paper not in {"plain", "lined", "grid"}:
        raise ValueError("paper must be plain, lined or grid")
    if ink not in {"blue", "black"}:
        raise ValueError("ink must be blue or black")
    if not text.strip():
        raise ValueError("text cannot be empty")

    rng = random.Random(seed)
    ink_color = (35, 65, 145) if ink == "blue" else (35, 35, 38)
    font = _font(30 if style == "normal" else 31)
    lines = _wrap(text.strip(), font, PAGE_W - 2 * MARGIN_X - 100)
    line_height = 52
    pages: list[Image.Image] = []
    page = Image.new("RGB", (PAGE_W, PAGE_H), (255, 255, 252))
    _paper(ImageDraw.Draw(page), paper)
    y = TOP + 20

    for line in lines:
        if y + line_height > PAGE_H - BOTTOM:
            pages.append(page)
            page = Image.new("RGB", (PAGE_W, PAGE_H), (255, 255, 252))
            _paper(ImageDraw.Draw(page), paper)
            y = TOP + 20
        if style == "realistic":
            _draw_realistic(page, line, y, font, ink_color, rng)
        else:
            ImageDraw.Draw(page).text((MARGIN_X + 70, y), line, font=font, fill=ink_color)
        y += line_height + (rng.randint(-2, 3) if style == "realistic" else 0)
    pages.append(page)

    output = BytesIO()
    rgb_pages = [p.convert("RGB") for p in pages]
    rgb_pages[0].save(output, format="PDF", save_all=True, append_images=rgb_pages[1:], resolution=150)
    return output.getvalue()
