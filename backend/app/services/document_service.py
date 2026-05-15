import os
import logging
from pathlib import Path
from io import BytesIO
from uuid import uuid4

import fitz
import google.generativeai as genai
from docx import Document as DocxDocument
from pypdf import PdfReader
from PIL import Image

from app.core.config import get_settings
from app.utils.text import sanitize_text


logger = logging.getLogger(__name__)


class DocumentService:
    ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

    def __init__(self) -> None:
        self.settings = get_settings()
        os.makedirs(self.settings.upload_dir, exist_ok=True)
        if self.settings.gemini_api_key:
            genai.configure(api_key=self.settings.gemini_api_key)

    def validate_file(self, filename: str) -> str:
        ext = Path(filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            raise ValueError("Unsupported file type")
        return ext

    def persist_upload(self, filename: str, data: bytes) -> str:
        safe_name = f"{uuid4().hex}_{Path(filename).name}"
        target_path = Path(self.settings.upload_dir) / safe_name

        if len(data) > self.settings.max_upload_size_mb * 1024 * 1024:
            raise ValueError("File exceeds max size")

        target_path.write_bytes(data)
        return str(target_path)

    def extract_text(self, filepath: str, file_ext: str) -> str:
        if file_ext == ".pdf":
            return self._extract_pdf(filepath)
        if file_ext == ".docx":
            return self._extract_docx(filepath)
        if file_ext == ".txt":
            return sanitize_text(Path(filepath).read_text(encoding="utf-8", errors="ignore"))
        raise ValueError("Unsupported file type")

    def _extract_pdf(self, filepath: str) -> str:
        reader = PdfReader(filepath)
        extracted_pages: list[str] = []

        for page_index, page in enumerate(reader.pages):
            text = sanitize_text(page.extract_text() or "")
            if text:
                extracted_pages.append(text)
                continue

            ocr_text = self._ocr_pdf_page(filepath, page_index)
            if ocr_text:
                extracted_pages.append(ocr_text)

        text = "\n\n".join(extracted_pages)
        return sanitize_text(text)

    def _ocr_pdf_page(self, filepath: str, page_index: int) -> str:
        if not self.settings.gemini_api_key:
            return ""

        try:
            with fitz.open(filepath) as pdf_doc:
                page = pdf_doc.load_page(page_index)
                pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(BytesIO(pixmap.tobytes("png")))

            prompt = (
                "Extract all readable text from this document page. "
                "Preserve headings, lists, and table-like structures as plain text. "
                "Return only the extracted text."
            )

            for model_name in ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash"]:
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content([prompt, image])
                    text = sanitize_text(response.text or "")
                    if text:
                        return text
                except Exception as exc:
                    logger.warning("OCR fallback failed for page %s with %s: %s", page_index + 1, model_name, exc)
                    continue
        except Exception as exc:
            logger.warning("Could not OCR PDF page %s: %s", page_index + 1, exc)

        return ""

    def _extract_docx(self, filepath: str) -> str:
        doc = DocxDocument(filepath)
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        return sanitize_text(text)
