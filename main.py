from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from core.config import TEMPLATES_DIR
from routes.generation import router as generation_router
from routes.health import router as health_router

app = FastAPI(
    title="Hall Ticket Generator",
    version="1.0.0",
)

app.include_router(health_router)
app.include_router(generation_router)

# Serve style.css and functional.js from /static/...
app.mount("/static", StaticFiles(directory=TEMPLATES_DIR), name="static")


@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse(TEMPLATES_DIR / "index.html")