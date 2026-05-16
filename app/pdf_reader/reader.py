import fitz  # PyMuPDF
from pathlib import Path

class PDFReader:
    """
    WHY PyMuPDF (fitz):
    Fastest Python PDF text extraction library.
    Unlike pdfplumber, it also gives you page layout, images, and metadata.
    Critical for phase 3: read → modify → regenerate.
    """

    def extract_text(self, pdf_path: str) -> str:
        """Extract all text from a PDF, preserving page structure."""
        doc = fitz.open(pdf_path)
        pages = []
        for i, page in enumerate(doc):
            text = page.get_text("text")
            pages.append(f"--- PAGE {i+1} ---\n{text}")
        doc.close()
        return "\n\n".join(pages)

    def extract_with_metadata(self, pdf_path: str) -> dict:
        """Extract text plus document metadata."""
        doc = fitz.open(pdf_path)
        return {
            "page_count": len(doc),
            "metadata": doc.metadata,
            "text": self.extract_text(pdf_path),
        }