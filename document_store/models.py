"""SQLModel models - combines Pydantic validation with database ORM"""

from typing import List, Optional
from datetime import datetime
from sqlmodel import SQLModel, Field
from pydantic import field_validator


class Document(SQLModel, table=True):
    """
    A document in the store.

    This single class serves as:
    - Database model (table="true" means it maps to a database table)
    - Pydantic model (automatically validates)
    - API response model (FastAPI uses it directly)

    No need for separate ORM models or request/response schemas!
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)  # index=True makes searches faster
    content: str
    tags: List[str] = Field(default=[])

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        """Ensure title is not empty and strip whitespace"""
        v = v.strip()
        if not v:
            raise ValueError("title cannot be empty")
        return v

    class Config:
        # Allow using Document in different contexts
        from_attributes = True


class DocumentCreate(SQLModel):
    """Schema for creating a document (no ID, created_at, updated_at)"""

    title: str
    content: str
    tags: List[str] = []


class DocumentResponse(SQLModel):
    """Schema for API responses (includes ID and timestamps)"""

    id: int
    title: str
    content: str
    tags: List[str]
    created_at: datetime
    updated_at: datetime


class SearchQuery(SQLModel):
    """Represents a search request"""

    query: str


class SearchResult(SQLModel):
    """Represents search results"""

    matched_documents: List[Document]
