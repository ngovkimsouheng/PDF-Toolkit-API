from fastapi import APIRouter, File, Query, UploadFile, status
from fastapi.responses import StreamingResponse

from app.schemas.pdf import ExtractTextResponse
from app.services.pdf_service import (
    extract_text_from_pdf,
    merge_pdfs,
    split_pdf,
)

router = APIRouter(prefix="/pdf", tags=["PDF Toolkit"])


@router.post(
    "/merge",
    response_class=StreamingResponse,
    status_code=status.HTTP_200_OK,
    summary="Merge multiple PDF files into one",
    responses={
        200: {
            "content": {"application/pdf": {"schema": {"type": "string", "format": "binary"}}},
            "description": "Merged PDF file",
        },
        400: {"description": "Invalid file type, corrupted PDF, or fewer than 2 files"},
    },
)
async def merge_pdf_endpoint(
    files: list[UploadFile] = File(..., description="Two or more PDF files to merge in order"),
):
    merged_stream = await merge_pdfs(files)
    return StreamingResponse(
        merged_stream,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="merged.pdf"'},
    )


@router.post(
    "/split",
    response_class=StreamingResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract a page range into a new PDF",
    responses={
        200: {
            "content": {"application/pdf": {"schema": {"type": "string", "format": "binary"}}},
            "description": "Split PDF file",
        },
        400: {"description": "Invalid page range or corrupted PDF"},
    },
)
async def split_pdf_endpoint(
    file: UploadFile = File(..., description="Source PDF file"),
    pages: str = Query(
        ...,
        description="Page range to extract (1-based)",
        openapi_examples={
            "range": {"summary": "Page range", "value": "1-3"},
            "mixed": {"summary": "Specific pages and ranges", "value": "1,3,5-6"},
        },
    ),
):
    split_stream = await split_pdf(file, pages)
    return StreamingResponse(
        split_stream,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="split.pdf"'},
    )


@router.post(
    "/extract-text",
    response_model=ExtractTextResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract text from an uploaded PDF as JSON",
    responses={
        400: {"description": "Invalid file type or corrupted PDF"},
    },
)
async def extract_text_endpoint(
    file: UploadFile = File(..., description="PDF file to extract text from"),
):
    return await extract_text_from_pdf(file)
