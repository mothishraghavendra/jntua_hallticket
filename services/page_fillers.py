import pymupdf

from core.coordinates import (
    PAGE_1_COORDS,
    PAGE_2_COORDS,
    PAGE_3_DUPLICATE_COORDS,
    PAGE_3_ORIGINAL_COORDS,
    HallTicketBlockCoordinates,
)
from schema.hallticket import HallTicketPayload
from services.pdf_primitives import (
    draw_checkmark,
    format_subject_name,
    insert_hall_ticket_chars,
    insert_image_box,
    prepare_image_box_bytes,
    insert_text,
)


def _mark_gender(page: pymupdf.Page, gender: str) -> None:
    normalized = gender.strip().lower()
    if normalized not in PAGE_1_COORDS.GENDER_CHECKBOXES:
        raise ValueError(f"Unsupported gender: {gender!r}")

    target_point = pymupdf.Point(*PAGE_1_COORDS.GENDER_CHECKBOXES[normalized])

    for widget in page.widgets() or []:
        if (
            widget.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX
            and target_point in widget.rect
        ):
            widget.field_value = widget.on_state()
            widget.update()
            return

    draw_checkmark(page, target_point)


def _mark_regulation(page: pymupdf.Page, regulation: str) -> None:
    normalized = regulation.strip().upper()
    if normalized not in PAGE_1_COORDS.REGULATION_TICKS:
        raise ValueError(f"Unsupported regulation: {regulation!r}")

    target_point = pymupdf.Point(*PAGE_1_COORDS.REGULATION_TICKS[normalized])
    draw_checkmark(page, target_point)


def fill_page_1(page: pymupdf.Page, payload: HallTicketPayload) -> None:
    insert_text(page, payload.academic.branch.upper(), PAGE_1_COORDS.BRANCH, fontsize=13)
    insert_text(page, payload.academic.semester, PAGE_1_COORDS.SEMESTER, fontsize=13)
    insert_text(page, payload.examination.month_year, PAGE_1_COORDS.MONTH_YEAR, fontsize=12)

    insert_hall_ticket_chars(
        page,
        payload.student.hall_ticket,
        PAGE_1_COORDS.HALL_TICKET,
        fontsize=12,
    )

    insert_text(page, payload.student.name, PAGE_1_COORDS.STUDENT_NAME, fontsize=12)
    insert_text(page, payload.student.father_name, PAGE_1_COORDS.FATHER_NAME, fontsize=12)

    _mark_gender(page, payload.student.gender)
    if payload.student.regulation:
        _mark_regulation(page, payload.student.regulation)

    for subject in payload.subjects:
        point = PAGE_1_COORDS.SUBJECTS[subject.number - 1]
        label = f"{subject.number}. {format_subject_name(subject.name)}"
        insert_text(page, label, point, fontsize=10)


def fill_page_2(page: pymupdf.Page, payload: HallTicketPayload) -> None:
    insert_text(page, payload.certificate.name, PAGE_2_COORDS.CERTIFICATE_NAME, fontsize=12)
    insert_text(page, payload.certificate.date, PAGE_2_COORDS.CERTIFICATE_DATE, fontsize=12)


def _fill_page_3_block(
    page: pymupdf.Page,
    payload: HallTicketPayload,
    prepared_image_bytes: bytes | None,
    coords: HallTicketBlockCoordinates,
) -> None:
    insert_hall_ticket_chars(page, payload.student.hall_ticket, coords.HALL_TICKET, fontsize=12)
    insert_text(page, payload.student.name, coords.STUDENT_NAME, fontsize=12)
    insert_text(page, payload.student.father_name, coords.FATHER_NAME, fontsize=12)
    insert_text(page, payload.examination.month_year, coords.MONTH_YEAR, fontsize=12)
    insert_text(page, payload.student.type, coords.EXAM_TYPE, fontsize=12)
    insert_text(page, payload.academic.year, coords.YEAR, fontsize=12)
    insert_text(page, payload.academic.semester, coords.SEMESTER, fontsize=12)

    for subject in payload.subjects:
        point = coords.SUBJECTS[subject.number - 1]
        insert_text(page, format_subject_name(subject.name), point, fontsize=10)

    if prepared_image_bytes is not None:
        insert_image_box(
            page,
            prepared_image_bytes,
            coords.PHOTO_TOP_LEFT,
            coords.PHOTO_BOTTOM_RIGHT,
        )


def fill_page_3(
    page: pymupdf.Page,
    payload: HallTicketPayload,
    raw_image_bytes: bytes | None,
) -> None:
    prepared_image_bytes = None
    if raw_image_bytes is not None:
        prepared_image_bytes = prepare_image_box_bytes(
            raw_image_bytes,
            PAGE_3_DUPLICATE_COORDS.PHOTO_TOP_LEFT,
            PAGE_3_DUPLICATE_COORDS.PHOTO_BOTTOM_RIGHT,
            payload.photo_options,
        )

    _fill_page_3_block(page, payload, prepared_image_bytes, PAGE_3_DUPLICATE_COORDS)
    _fill_page_3_block(page, payload, prepared_image_bytes, PAGE_3_ORIGINAL_COORDS)


def fill_page_4(page: pymupdf.Page, payload: HallTicketPayload) -> None:
    pass