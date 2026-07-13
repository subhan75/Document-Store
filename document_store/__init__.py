"""Document Store Package

A professional document storage system with SQLModel,
async support, error handling, and Pydantic validation.
"""

from .models import Document, DocumentCreate, DocumentResponse, SearchQuery, SearchResult
from .store import DocumentStore
from .exceptions import AppError, NotFoundError, ValidationError, ExternalServiceError
from .config import settings

__version__ = "0.1.0"
__all__ = [
    "Document",
    "DocumentCreate",
    "DocumentResponse",
    "SearchQuery",
    "SearchResult",
    "DocumentStore",
    "AppError",
    "NotFoundError",
    "ValidationError",
    "ExternalServiceError",
    "settings",
]
