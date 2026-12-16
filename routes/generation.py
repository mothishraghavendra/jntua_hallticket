import json

import httpx
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from core.config import MAX_UPLOAD_SIZE_BYTES, TELEGRAM_BOT_TOKEN
from schema.hallticket import HallTicketPayload
from services.generator import HallTicketGeneratorService

router = APIRouter(prefix="/api/v1/hallticket", tags=["Hall Ticket"])
generator_service = HallTicketGeneratorService()


@router.post("/generate")
async def generate_hallticket(
    request: Request,
    payload: str = Form(..., description="JSON string matching HallTicketPayload"),
    chat_id: str | None = Form(None, alias="chatId"),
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

    if chat_id:
        if not TELEGRAM_BOT_TOKEN:
            return JSONResponse(
                status_code=500,
                content={"detail": "Telegram delivery is not configured."},
            )

        telegram_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument"
        telegram_filename = f"{parsed_data.student.hall_ticket or 'hallticket'}.pdf"
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                telegram_response = await client.post(
                    telegram_url,
                    data={
                        "chat_id": str(chat_id),
                        "caption": "✅ Here is your generated Hall Ticket!",
                    },
                    files={
                        "document": (telegram_filename, pdf_bytes, "application/pdf"),
                    },
                )
            telegram_response.raise_for_status()
            telegram_result = telegram_response.json()
            if not isinstance(telegram_result, dict) or not telegram_result.get("ok"):
                raise ValueError("Telegram rejected the document.")
        except (httpx.HTTPError, ValueError):
            return JSONResponse(
                status_code=500,
                content={"detail": "Telegram delivery failed."},
            )

        return JSONResponse(status_code=200, content={"status": "sent"})

    filename = f"hallticket_{parsed_data.student.hall_ticket}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )