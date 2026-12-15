from pathlib import Path
import pymupdf

from core.config import TEMPLATE_PDF_PATH
from schema.hallticket import HallTicketPayload
from services.page_fillers import (
    fill_page_1,
    fill_page_2,
    fill_page_3,
    fill_page_4,
)

TEMPLATE_BYTES = TEMPLATE_PDF_PATH.read_bytes() if TEMPLATE_PDF_PATH.is_file() else None


class HallTicketGeneratorService:
    def __init__(self, template_path: Path = TEMPLATE_PDF_PATH):
        self.template_path = template_path
        if template_path == TEMPLATE_PDF_PATH:
            self.template_bytes = TEMPLATE_BYTES
        else:
            self.template_bytes = template_path.read_bytes() if template_path.is_file() else None

    def generate(self, payload: HallTicketPayload, raw_image_bytes: bytes | None) -> bytes:
        if self.template_bytes is None:
            raise FileNotFoundError(f"PDF template not found at: {self.template_path}")

        doc = pymupdf.open(stream=self.template_bytes, filetype="pdf")
        try:
            if len(doc) < 4:
                raise ValueError(f"Expected at least 4 pages in template, found {len(doc)}.")

            fill_page_1(doc[0], payload)
            fill_page_2(doc[1], payload)
            fill_page_3(doc[2], payload, raw_image_bytes)
            fill_page_4(doc[3], payload)

            return doc.tobytes(garbage=1, deflate=True)
        finally:
            doc.close()