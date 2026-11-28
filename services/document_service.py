from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


def _register_unicode_font() -> str:
    candidates = [
        Path(reportlab.__file__).parent / "fonts" / "Vera.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    ]
    for font_path in candidates:
        if font_path.exists():
            try:
                pdfmetrics.registerFont(TTFont("TalabaUnicode", str(font_path)))
                return "TalabaUnicode"
            except Exception:
                continue
    return "Helvetica"


def build_docx(title: str, content: str) -> bytes:
    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(0.8)

    normal = document.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(12)

    heading = document.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = heading.add_run(title)
    run.bold = True
    run.font.size = Pt(16)

    document.add_paragraph()
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            document.add_paragraph()
            continue
        if len(line) < 100 and (
            line.isupper()
            or line.lower().startswith(("kirish", "xulosa", "reja", "foydalanilgan", "references"))
            or (line[:1].isdigit() and "." in line[:5])
        ):
            paragraph = document.add_heading(line, level=2)
        else:
            paragraph = document.add_paragraph(line)
            paragraph.paragraph_format.first_line_indent = Inches(0.25)
            paragraph.paragraph_format.space_after = Pt(6)

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 9)
    canvas.drawCentredString(A4[0] / 2, 12 * mm, str(doc.page))
    canvas.restoreState()


def build_pdf(title: str, content: str) -> bytes:
    buffer = BytesIO()
    font_name = _register_unicode_font()
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TalabaTitle", parent=styles["Title"], fontName=font_name,
        fontSize=16, leading=21, alignment=TA_CENTER, spaceAfter=18,
    )
    body_style = ParagraphStyle(
        "TalabaBody", parent=styles["BodyText"], fontName=font_name,
        fontSize=10.5, leading=16, alignment=TA_LEFT, spaceAfter=8,
    )
    heading_style = ParagraphStyle(
        "TalabaHeading", parent=styles["Heading2"], fontName=font_name,
        fontSize=12, leading=16, spaceBefore=10, spaceAfter=7,
    )

    story = [Paragraph(escape(title), title_style)]
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 4))
            continue
        escaped = escape(line).replace("\n", "<br/>")
        is_heading = len(line) < 100 and (
            line.isupper()
            or line.lower().startswith(("kirish", "xulosa", "reja", "foydalanilgan", "references"))
            or (line[:1].isdigit() and "." in line[:5])
        )
        story.append(Paragraph(escaped, heading_style if is_heading else body_style))

    pdf = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=22 * mm, leftMargin=25 * mm,
        topMargin=22 * mm, bottomMargin=22 * mm,
        title=title, author="Talaba AI",
    )
    pdf.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()
