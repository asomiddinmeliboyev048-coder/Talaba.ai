from services.document_service import build_docx, build_pdf


def test_build_docx_returns_docx_bytes():
    result = build_docx("Sinov mavzusi", "KIRISH\nBu sinov matni.")
    assert result.startswith(b"PK")
    assert len(result) > 500


def test_build_pdf_returns_pdf_bytes():
    result = build_pdf("Sinov mavzusi", "KIRISH\nBu sinov matni.")
    assert result.startswith(b"%PDF")
    assert len(result) > 500
