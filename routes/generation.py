import json
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from core.config import MAX_UPLOAD_SIZE_BYTES
from schema.hallticket import HallTicketPayload
from services.generator import HallTicketGeneratorService

router = APIRouter(prefix="/api/v1/hallticket", tags=["Hall Ticket"])
generator_service = HallTicketGeneratorService()


@router.post("/generate")
async def generate_hallticket(
    request: Request,
    payload: str = Form(..., description="JSON string matching HallTicketPayload"),
    photo: UploadFile | None = File(None, description="Student photograph (PNG/JPG/WEBP)"),
):
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > MAX_UPLOAD_SIZE_BYTES:
                raise HTTPException(status_code=413, detail="Request exceeds the 5 MB limit.")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Invalid Content-Length header.") from exc

    payload_size = len(payload.encode("utf-8"))
    if payload_size > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Request exceeds the 5 MB limit.")

    try:
        parsed_data = HallTicketPayload.model_validate(json.loads(payload))
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON payload: {exc}")
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors())

    raw_image_bytes = None
    if photo is not None:
        try:
            if photo.content_type not in {"image/png", "image/jpeg", "image/webp"}:
                raise HTTPException(status_code=400, detail="Photo must be PNG, JPEG, or WEBP.")
            remaining_size = MAX_UPLOAD_SIZE_BYTES - payload_size
            if photo.size is not None and photo.size > remaining_size:
                raise HTTPException(status_code=413, detail="Photo exceeds the 5 MB limit.")

            raw_image_bytes = await photo.read(remaining_size + 1)
            if len(raw_image_bytes) > remaining_size:
                raise HTTPException(status_code=413, detail="Photo exceeds the 5 MB limit.")
            if not raw_image_bytes:
                raise HTTPException(status_code=400, detail="Uploaded photo file is empty.")
        finally:
            await photo.close()

    try:
        pdf_bytes = await run_in_threadpool(
            generator_service.generate,
            parsed_data,
            raw_image_bytes,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {exc}")

    filename = f"hallticket_{parsed_data.student.hall_ticket}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )