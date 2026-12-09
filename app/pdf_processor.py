from pathlib import Path

import pymupdf

from app.config import settings


class PDFValidationError(ValueError):
    """Raised when an uploaded PDF is invalid."""
    pass


class PDFProcessor:

    def __init__(self):
        self.max_size_bytes = (
            settings.MAX_PDF_SIZE_MB * 1024 * 1024
        )

    def validate_pdf(self,filename: str, file_bytes: bytes) -> None:

        # Validate file extension
        if Path(filename).suffix.lower() != ".pdf":
            raise PDFValidationError("Only PDF files are supported.")

        # Validate empty file
        if not file_bytes:
            raise PDFValidationError("The uploaded file is empty.")

        # Validate file size
        if len(file_bytes) > self.max_size_bytes:
            raise PDFValidationError(
                f"PDF size must not exceed "
                f"{settings.MAX_PDF_SIZE_MB} MB."
            )

        # Validate PDF signature
        if not file_bytes.startswith(b"%PDF-"):
            raise PDFValidationError("The uploaded file is not a valid PDF.")

    def extract_pages(
        self,
        filename: str,
        file_bytes: bytes
    ) -> list[dict]:

        self.validate_pdf(filename, file_bytes)

        pages = []

        try:

            with pymupdf.open(
                stream=file_bytes,
                filetype="pdf"
            ) as document:

                if document.needs_pass:
                    raise PDFValidationError(
                        "Password-protected PDFs "
                        "are not supported."
                    )

                if document.is_repaired:
                    raise PDFValidationError(
                        "The PDF is corrupted or damaged."
                    )

                if len(document) == 0:
                    raise PDFValidationError(
                        "The PDF contains no pages."
                    )

                for page_index, page in enumerate(document):

                    text = page.get_text(
                        "text",
                        sort=True
                    )

                    if not text.strip():
                        continue

                    pages.append({
                        "page": page_index + 1,
                        "text": text
                    })

        except PDFValidationError:
            raise

        except (
            pymupdf.FileDataError,
            RuntimeError,
            ValueError
        ) as exc:

            raise PDFValidationError(
                "Unable to read the PDF. "
                "The file may be corrupted."
            ) from exc

        if not pages:
            raise PDFValidationError(
                "No extractable text found in the PDF. "
                "Scanned PDFs may require OCR."
            )

        return pages


pdf_processor = PDFProcessor()