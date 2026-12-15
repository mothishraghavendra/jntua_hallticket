from typing import Sequence
import pymupdf

from core.config import IMAGE_RENDER_SCALE
from core.coordinates import PointTuple
from schema.hallticket import PhotoOptions
from services.image_processor import prepare_photo_bytes


def format_subject_name(name: str) -> str:
    return str(name).title().replace("(Oe-", "(OE-")


def insert_text(
    page: pymupdf.Page,
    text: str,
    point: PointTuple,
    fontsize: float = 12,
) -> None:
    x, y = point
    if x is None or y is None:
        return

    page.insert_text(
        (x, y),
        str(text),
        fontsize=fontsize,
        fontname="helv",
        color=(0, 0, 0),
    )


def insert_hall_ticket_chars(
    page: pymupdf.Page,
    hall_ticket: str,
    positions: Sequence[PointTuple],
    fontsize: float = 12,
) -> None:
    if len(hall_ticket) > len(positions):
        raise ValueError(
            f"Hall ticket has {len(hall_ticket)} characters, "
            f"but only {len(positions)} positions were provided."
        )

    for char, point in zip(hall_ticket, positions):
        insert_text(page, char, point, fontsize=fontsize)


def draw_checkmark(page: pymupdf.Page, target_point: pymupdf.Point) -> None:
    stroke_kwargs = {
        "color": (0, 0, 0),
        "width": 2.0,
        "lineCap": 1,
        "lineJoin": 1,
    }
    page.draw_polyline(
        [
            pymupdf.Point(target_point.x - 6, target_point.y + 0.5),
            pymupdf.Point(target_point.x - 2, target_point.y + 4.5),
            pymupdf.Point(target_point.x - 0.8, target_point.y + 6.5),
        ],
        **stroke_kwargs,
    )
    page.draw_polyline(
        [
            pymupdf.Point(target_point.x - 0.8, target_point.y + 6.5),
            pymupdf.Point(target_point.x + 14, target_point.y - 13),
        ],
        **stroke_kwargs,
    )


def insert_image_box(
    page: pymupdf.Page,
    image_bytes: bytes,
    top_left: PointTuple,
    bottom_right: PointTuple,
) -> None:
    x0, y0 = top_left
    x1, y1 = bottom_right
    if None in (x0, y0, x1, y1):
        return

    rect = pymupdf.Rect(x0, y0, x1, y1)
    page.insert_image(rect, stream=image_bytes)


def prepare_image_box_bytes(
    raw_image_bytes: bytes,
    top_left: PointTuple,
    bottom_right: PointTuple,
    photo_options: PhotoOptions,
) -> bytes | None:
    x0, y0 = top_left
    x1, y1 = bottom_right
    if None in (x0, y0, x1, y1):
        return None

    rect = pymupdf.Rect(x0, y0, x1, y1)
    target_w = max(1, int(rect.width * IMAGE_RENDER_SCALE))
    target_h = max(1, int(rect.height * IMAGE_RENDER_SCALE))
    return prepare_photo_bytes(raw_image_bytes, target_w, target_h, photo_options)