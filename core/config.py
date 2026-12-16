import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
TEMPLATE_PDF_PATH = TEMPLATES_DIR / "template.pdf"

DEFAULT_ZOOM_OUT: float = 0.08
DEFAULT_ZOOM_IN: float = 0.00
WHITE_BACKGROUND: bool = True
IMAGE_RENDER_SCALE: int = 4
MAX_UPLOAD_SIZE_BYTES: int = 5 * 1024 * 1024
MAX_IMAGE_PIXELS: int = 80_000_000
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")