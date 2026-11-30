
import fitz
import pytesseract
from PIL import Image
from io import BytesIO

# Windows Tesseract installation path
import os

tesseract_path = os.getenv("TESSERACT_CMD")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract selectable text from PDFs.
    If a page is scanned and has no selectable text,
    use Tesseract OCR to recognize its text.
    """

    extracted_text = []

    try:
        with fitz.open(file_path) as document:

            for page_number, page in enumerate(document, start=1):

                # First try normal PDF text extraction
                page_text = page.get_text("text").strip()

                # If no selectable text exists, use OCR
                if not page_text:

                    pix = page.get_pixmap(dpi=200)

                    image_bytes = pix.tobytes("png")

                    image = Image.open(
                        BytesIO(image_bytes)
                    )

                    page_text = pytesseract.image_to_string(
                        image,
                        lang="eng"
                    ).strip()

                    extraction_method = "OCR"

                else:
                    extraction_method = "PDF text"

                if page_text:
                    extracted_text.append(
                        f"\n--- Page {page_number} "
                        f"({extraction_method}) ---\n"
                        f"{page_text}"
                    )

        return "\n".join(extracted_text).strip()

    except Exception as error:
        raise ValueError(
            f"Could not read PDF: {error}"
        )
