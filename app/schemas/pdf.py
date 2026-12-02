from pydantic import BaseModel, Field


class PageText(BaseModel):
    page_number: int = Field(..., description="1-based index of the PDF page")
    text: str = Field(..., description="Extracted text content from the page")


class ExtractTextResponse(BaseModel):
    filename: str = Field(..., description="Original uploaded filename")
    total_pages: int = Field(..., description="Total number of pages in the PDF")
    pages: list[PageText] = Field(..., description="Extracted text per page")
