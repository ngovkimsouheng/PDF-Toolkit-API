# PDF Toolkit API

A RESTful microservice built with **FastAPI**, **Pydantic**, and **pypdf** to merge multiple PDFs, split page ranges into a new PDF, and extract text from PDF documents as JSON.

## Project Structure

```text
pdf-toolkit-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app initialization, OpenAPI config, health check
│   ├── routers/
│   │   ├── __init__.py
│   │   └── pdf.py           # APIRouter (/pdf) endpoint definitions
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── pdf.py           # Pydantic request/response models
│   └── services/
│       ├── __init__.py
│       └── pdf_service.py   # PDF validation, merging, splitting, and text extraction
├── requirements.txt
└── README.md
```

## Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/ngovkimsouheng/PDF-Toolkit-API.git
cd PDF-Toolkit-API
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the development server

```bash
uvicorn app.main:app --reload
```
*(Or using FastAPI CLI: `fastapi dev app/main.py`)*

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc
- **Health Check:** http://127.0.0.1:8000/

---

## Endpoints & Example Requests

### `GET /`
Health check endpoint.

```bash
curl http://127.0.0.1:8000/
```

Response (`200 OK`):
```json
{
  "message": "PDF Toolkit API is running. Visit /docs for Swagger UI."
}
```

---

### `POST /pdf/merge`
Merge two or more uploaded PDF files in order into a single downloadable PDF.

```bash
curl -X POST "http://127.0.0.1:8000/pdf/merge" \
  -F "files=@file1.pdf;type=application/pdf" \
  -F "files=@file2.pdf;type=application/pdf" \
  --output merged.pdf
```

- **Success (`200 OK`):** Returns `merged.pdf` (`application/pdf`).
- **Errors (`400 Bad Request`):** Fewer than 2 files, non-PDF file, empty file, or corrupted/encrypted PDF.
- **Validation Error (`422 Unprocessable Entity`):** Missing `files` field.

---

### `POST /pdf/split`
Extract a 1-based page range (e.g. `1-3` or `1,3,5-6`) from an uploaded PDF into a new PDF.

```bash
curl -X POST "http://127.0.0.1:8000/pdf/split?pages=1-3" \
  -F "file=@sample.pdf;type=application/pdf" \
  --output split.pdf
```

- **Success (`200 OK`):** Returns `split.pdf` (`application/pdf`).
- **Errors (`400 Bad Request`):** Invalid page range format, out-of-bounds page number, non-PDF file, empty file, or corrupted/encrypted PDF.
- **Validation Error (`422 Unprocessable Entity`):** Missing `file` or `pages` parameter.

---

### `POST /pdf/extract-text`
Extract text content page-by-page from an uploaded PDF as JSON.

```bash
curl -X POST "http://127.0.0.1:8000/pdf/extract-text" \
  -F "file=@sample.pdf;type=application/pdf"
```

Response (`200 OK`):
```json
{
  "filename": "sample.pdf",
  "total_pages": 2,
  "pages": [
    {
      "page_number": 1,
      "text": "Hello from page 1"
    },
    {
      "page_number": 2,
      "text": "Hello from page 2"
    }
  ]
}
```

- **Errors (`400 Bad Request`):** Non-PDF file, empty file, or corrupted/encrypted PDF.
- **Validation Error (`422 Unprocessable Entity`):** Missing `file` field.
