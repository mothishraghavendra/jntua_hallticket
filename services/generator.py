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


class HallTicketGeneratorService:
    def __init__(self, template_path: Path = TEMPLATE_PDF_PATH):
        self.template_path = template_path

    def generate(self, payload: HallTicketPayload, raw_image_bytes: bytes | None) -> bytes:
        if not self.template_path.exists():
            raise FileNotFoundError(f"PDF template not found at: {self.template_path}")

        doc = pymupdf.open(self.template_path)
        try:
            if len(doc) < 4:
                raise ValueError(f"Expected at least 4 pages in template, found {len(doc)}.")

            fill_page_1(doc[0], payload)
            fill_page_2(doc[1], payload)
            fill_page_3(doc[2], payload, raw_image_bytes)
            fill_page_4(doc[3], payload)

            return doc.tobytes(garbage=3, deflate=True)
        finally:
            doc.close()