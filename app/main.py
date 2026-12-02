from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from app.routers import pdf
from app.schemas.pdf import HealthResponse

app = FastAPI(
    title="PDF Toolkit API",
    description="RESTful API built with FastAPI and pypdf to merge, split, and extract text from PDF documents.",
    version="1.0.0",
)

app.include_router(pdf.router)


def _patch_binary_schemas(node: object) -> None:
    """Replace OpenAPI 3.1 contentMediaType with format: binary so Swagger UI renders file pickers."""
    if isinstance(node, dict):
        if node.get("type") == "string" and node.get("contentMediaType") == "application/octet-stream":
            node.pop("contentMediaType", None)
            node["format"] = "binary"
        for value in node.values():
            _patch_binary_schemas(value)
    elif isinstance(node, list):
        for item in node:
            _patch_binary_schemas(item)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        openapi_version="3.0.2",
        description=app.description,
        routes=app.routes,
    )
    _patch_binary_schemas(openapi_schema.get("components", {}).get("schemas", {}))
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.get("/", response_model=HealthResponse, tags=["Health"])
async def root():
    return HealthResponse(message="PDF Toolkit API is running. Visit /docs for Swagger UI.")