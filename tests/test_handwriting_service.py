from services.handwriting_service import build_handwriting_pdf


def test_build_handwriting_pdf_normal():
    result = build_handwriting_pdf("Salom, Talaba AI!", style="normal", paper="plain", ink="black")
    assert result.startswith(b"%PDF")
    assert len(result) > 1000


def test_build_handwriting_pdf_realistic_multiple_pages():
    result = build_handwriting_pdf("Bu sinov matni. " * 900, style="realistic", paper="lined", ink="blue", seed=7)
    assert result.startswith(b"%PDF")
    assert len(result) > 1000
