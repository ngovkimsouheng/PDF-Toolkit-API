from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    message: str = Field(..., description="API health status message")


class SplitQueryParams(BaseModel):
    pages: str = Field(
        ...,
        description="Page range to extract (1-based, e.g. '1-3' or '1,3,5-6')",
        json_schema_extra={"example": "1-3"},
    )


class PageText(BaseModel):
    page_number: int = Field(..., description="1-based index of the PDF page")
    text: str = Field(..., description="Extracted text content from the page")


class ExtractTextResponse(BaseModel):
    filename: str = Field(..., description="Original uploaded filename")
    total_pages: int = Field(..., description="Total number of pages in the PDF")
    pages: list[PageText] = Field(..., description="Extracted text per page")
