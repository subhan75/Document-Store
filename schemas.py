"""API request/response schemas (using SQLModel)"""

from document_store.models import DocumentCreate, DocumentResponse

# Re-export for convenience
__all__ = ["DocumentCreate", "DocumentResponse"]
