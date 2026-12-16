# JNTUA_HallTicket

**JNTUA_HallTicket** is a web application built specifically for students of **JNTUA College of Engineering, Anantapur (JNTUA CEA)** to generate semester examination hall tickets in strict compliance with the official JNTUA CEA template and formatting standards.

---

## Overview

Designed exclusively around the official **JNTUA CEA** hall ticket layout and institutional standards, this platform maps student credentials, academic details, examination subjects, regulation ticks (`R20`, `R23`, `R26`), gender selections, and passport photographs directly onto the prescribed multi-page template—producing clean, print-ready PDF documents entirely in memory.

---

## Key Features

* **JNTUA CEA Standard Alignment:** Preserves exact PDF coordinate mappings across all four pages (Application Form, Certificate Page, Duplicate & Original Hall Tickets, and Instructions).
* **Smart Photograph Processing:** Automatically maintains aspect ratio, applies configurable zoom-in/zoom-out framing with white passport padding, and fits the photo cleanly into both Duplicate and Original hall ticket slots without stretching.
* **Auto-Saving Student Drafts (`localStorage`):** Automatically saves entered details and dynamically added subjects in the student's browser so accidental page refreshes do not erase progress. Drafts are cleared only when the explicit **Reset** action is confirmed.
* **Stateless In-Memory Generation:** Processes images and PDFs directly in memory via PyMuPDF and Pillow—requiring no database or persistent server storage.
* **Modular FastAPI Architecture:** Separates configuration, coordinate definitions, Pydantic validation schemas, processing services, and API routes.

## Telegram Mini App

The form sends generated hall tickets to the Telegram user's chat when opened as a Telegram Mini App. Configure the bot token in the server environment before starting the application:

```bash
export TELEGRAM_BOT_TOKEN="your-bot-token"
```

Without a Telegram user context, the application continues to return and download the generated PDF in the browser as before.

---

## Project Structure

```text
tickets_gen/
├── core/
│   ├── config.py            # Paths, image scale, and zoom defaults
│   └── coordinates.py       # Exact PDF coordinates for Pages 1–3
├── routes/
│   ├── generation.py        # POST /api/v1/hallticket/generate endpoint
│   └── health.py            # GET /health status endpoint
├── schema/
│   └── hallticket.py        # Pydantic models for request validation
├── services/
│   ├── generator.py         # End-to-end PDF pipeline orchestrator
│   ├── image_processor.py   # Photo zoom, crop, and LANCZOS fitting
│   ├── page_fillers.py      # Page-by-page coordinate mapping
│   └── pdf_primitives.py    # Text, character-box, checkmark & image helpers
├── templates/
│   ├── functional.js        # Form handling & localStorage draft persistence
│   ├── index.html           # Student hall ticket entry form
│   ├── style.css            # Frontend styling
│   └── template.pdf         # Official JNTUA CEA multi-page PDF template
├── main.py                  # FastAPI application entrypoint
├── pyproject.toml           # Project dependencies (uv)
└── README.md