import io
import re
from fastapi import HTTPException, UploadFile, status
from pypdf import PdfReader, PdfWriter
from pypdf.errors import PdfReadError

from app.schemas.pdf import ExtractTextResponse, PageText


def _validate_pdf_file(file: UploadFile) -> None:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file '{file.filename}'. Only .pdf files are allowed.",
        )
    if file.content_type not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported content type '{file.content_type}' for '{file.filename}'.",
        )


def _corrupted_pdf_error(filename: str | None) -> HTTPException:
    label = f": '{filename}'" if filename else ""
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Corrupted or encrypted PDF file{label}.",
    )


async def _load_pdf_reader(file: UploadFile) -> PdfReader:
    """Validate, read, and parse an uploaded PDF into a decrypted PdfReader."""
    _validate_pdf_file(file)
    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Uploaded file '{file.filename}' is empty.",
        )

    try:
        reader = PdfReader(io.BytesIO(content))
        if reader.is_encrypted:
            raise _corrupted_pdf_error(file.filename)
        # Touch pages count here so encrypted/malformed page trees fail immediately with 400.
        _ = len(reader.pages)
        return reader
    except PdfReadError as exc:
        raise _corrupted_pdf_error(file.filename) from exc


def _parse_page_range(pages_str: str, max_pages: int) -> list[int]:
    pages_str = pages_str.strip()
    if not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", pages_str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid page range format. Use formats like '1-3' or '1,3,5-6'.",
        )

    indices: list[int] = []
    for part in pages_str.split(","):
        if "-" in part:
            start_str, end_str = part.split("-", 1)
            start, end = int(start_str), int(end_str)
            if start < 1 or end > max_pages or start > end:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Page range '{part}' is out of bounds (document has {max_pages} pages).",
                )
            indices.extend(range(start - 1, end))
        else:
            page = int(part)
            if page < 1 or page > max_pages:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Page {page} is out of bounds (document has {max_pages} pages).",
                )
            indices.append(page - 1)

    return indices


async def merge_pdfs(files: list[UploadFile]) -> io.BytesIO:
    if len(files) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least two PDF files are required to merge.",
        )

    writer = PdfWriter()
    for file in files:
        reader = await _load_pdf_reader(file)
        try:
            for page in reader.pages:
                writer.add_page(page)
        except PdfReadError as exc:
            raise _corrupted_pdf_error(file.filename) from exc

    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    return output


async def split_pdf(file: UploadFile, pages: str) -> io.BytesIO:
    reader = await _load_pdf_reader(file)
    selected_indices = _parse_page_range(pages, len(reader.pages))

    writer = PdfWriter()
    try:
        for idx in selected_indices:
            writer.add_page(reader.pages[idx])
    except PdfReadError as exc:
        raise _corrupted_pdf_error(file.filename) from exc

    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    return output


async def extract_text_from_pdf(file: UploadFile) -> ExtractTextResponse:
    reader = await _load_pdf_reader(file)

    extracted_pages: list[PageText] = []
    try:
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            extracted_pages.append(PageText(page_number=index, text=text.strip()))
    except PdfReadError as exc:
        raise _corrupted_pdf_error(file.filename) from exc

    return ExtractTextResponse(
        filename=file.filename or "uploaded.pdf",
        total_pages=len(reader.pages),
        pages=extracted_pages,
    )
