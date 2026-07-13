"""FastAPI application with SQLModel database"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from sqlalchemy.ext.asyncio import AsyncSession

from document_store import NotFoundError, ValidationError
from document_store.store import DocumentStore
from document_store.database import init_db, close_db, get_session
from document_store.models import Document, DocumentCreate, DocumentResponse
from document_store.utils import get_logger

logger = get_logger(__name__)


# ============ Lifespan Events ============


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app startup and shutdown"""
    # Startup
    logger.info("🚀 Starting up application...")
    await init_db()
    logger.info("✅ Application ready!")
    yield
    # Shutdown
    logger.info("🛑 Shutting down application...")
    await close_db()
    logger.info("✅ Shutdown complete")


# Initialize FastAPI app
app = FastAPI(title="Document Store API", version="0.1.0", lifespan=lifespan)


# ============ Exception Handlers ============


@app.exception_handler(NotFoundError)
async def handle_not_found(_request: Request, exc: NotFoundError):
    """Convert NotFoundError to 404 JSON response"""
    logger.error(f"NotFoundError: {str(exc)}")
    return JSONResponse(
        status_code=404,
        content={
            "error": "NotFoundError",
            "message": str(exc),
            "status_code": 404,
        },
    )


@app.exception_handler(ValidationError)
async def handle_validation_error(_request: Request, exc: ValidationError):
    """Convert ValidationError to 400 JSON response"""
    logger.error(f"ValidationError: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={
            "error": "ValidationError",
            "message": str(exc),
            "status_code": 400,
        },
    )


@app.exception_handler(Exception)
async def handle_generic_error(_request: Request, exc: Exception):
    """Convert unexpected errors to 500 JSON response"""
    logger.error(f"Unexpected error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred",
            "status_code": 500,
        },
    )


# ============ Middleware ============


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests and responses"""
    logger.info(f"→ {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"← {response.status_code} {request.method} {request.url.path}")
    return response


# ============ Routes ============


@app.post("/documents", response_model=DocumentResponse, status_code=201)
async def create_document(
    doc: DocumentCreate,
    session: AsyncSession = Depends(get_session),
) -> DocumentResponse:
    """
    Create a new document.

    The database automatically generates the ID.

    Request Body:
        title: Document title
        content: Document content
        tags: List of tags

    Returns: Created document with ID and timestamps
    """
    logger.info(f"Creating new document: '{doc.title}'")

    store = DocumentStore(session)
    created_doc = await store.add(doc)

    return created_doc


@app.get("/documents/{id}", response_model=DocumentResponse)
async def get_document(
    id: int,
    session: AsyncSession = Depends(get_session),
) -> DocumentResponse:
    """
    Retrieve a document by ID.

    Path Parameters:
        id: Document ID

    Returns: Document if found
    Raises: NotFoundError (404) if document doesn't exist
    """
    logger.info(f"Fetching document with id={id}")

    store = DocumentStore(session)
    document = await store.get(id)

    return document


@app.delete("/documents/{id}", status_code=204)
async def delete_document(
    id: int,
    session: AsyncSession = Depends(get_session),
):
    """
    Delete a document by ID.

    Path Parameters:
        id: Document ID

    Returns: 204 No Content if successful
    Raises: NotFoundError (404) if document doesn't exist
    """
    logger.info(f"Deleting document with id={id}")

    store = DocumentStore(session)
    await store.delete(id)

    return None


@app.get("/documents/search")
async def search_documents(
    query: str,
    session: AsyncSession = Depends(get_session),
):
    """
    Search for documents by query.

    Searches in both title and content fields (case-insensitive).

    Query Parameters:
        query: Search term

    Returns: Dictionary with matched documents and count
    """
    logger.info(f"Searching for: '{query}'")

    store = DocumentStore(session)
    search_result = await store.search(query)

    return {
        "query": query,
        "count": len(search_result.matched_documents),
        "documents": search_result.matched_documents,
    }


# ============ Health Check ============


@app.get("/health")
async def health_check():
    """Simple health check endpoint"""
    return {
        "status": "healthy",
        "service": "Document Store API",
        "database": "PostgreSQL (SQLModel)",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
