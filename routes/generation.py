import json
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import ValidationError

from schema.hallticket import HallTicketPayload
from services.generator import HallTicketGeneratorService

router = APIRouter(prefix="/api/v1/hallticket", tags=["Hall Ticket"])
generator_service = HallTicketGeneratorService()


@router.post("/generate")
async def generate_hallticket(
    payload: str = Form(..., description="JSON string matching HallTicketPayload"),
    photo: UploadFile | None = File(None, description="Student photograph (PNG/JPG/WEBP)"),
):
    try:
        parsed_data = HallTicketPayload.model_validate(json.loads(payload))
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON payload: {exc}")
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors())

    raw_image_bytes = None
    if photo is not None:
        if photo.content_type not in {"image/png", "image/jpeg", "image/webp"}:
            raise HTTPException(status_code=400, detail="Photo must be PNG, JPEG, or WEBP.")

        raw_image_bytes = await photo.read()
        if not raw_image_bytes:
            raise HTTPException(status_code=400, detail="Uploaded photo file is empty.")

    try:
        pdf_bytes = generator_service.generate(parsed_data, raw_image_bytes)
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