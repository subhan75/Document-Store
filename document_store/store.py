"""Document store implementation with SQLModel"""

from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlmodel import Session

from .models import Document, DocumentCreate, SearchResult
from .exceptions import NotFoundError
from .utils import get_logger

logger = get_logger(__name__)


class DocumentStore:
    """Document store using SQLModel (Pydantic + SQLAlchemy combined)"""

    def __init__(self, session: AsyncSession):
        """Initialize with async database session"""
        self.session = session

    async def add(self, doc_create: DocumentCreate) -> Document:
        """
        Add a new document to the database.

        SQLModel automatically:
        - Validates input (Pydantic validation)
        - Creates database row
        - Returns typed object
        """
        logger.info(f"Adding document: {doc_create.title}")

        # Create Document instance from input
        db_doc = Document(
            title=doc_create.title,
            content=doc_create.content,
            tags=doc_create.tags,
        )

        # Add to session and commit (SQLModel handles this like SQLAlchemy)
        self.session.add(db_doc)
        await self.session.commit()
        await self.session.refresh(db_doc)

        logger.info(f"✅ Document created with id={db_doc.id}")
        return db_doc

    async def get(self, id: int) -> Document:
        """
        Get a document by ID.

        SQLModel query syntax is similar to SQLAlchemy but simpler.
        """
        logger.info(f"Fetching document with id={id}")

        # Create select statement
        statement = select(Document).where(Document.id == id)

        # Execute and get result
        result = await self.session.execute(statement)
        db_doc = result.scalar_one_or_none()

        if not db_doc:
            logger.error(f"❌ Document not found: id={id}")
            raise NotFoundError(f"Document with id {id} not found")

        logger.info(f"✅ Found document: {db_doc.title}")
        return db_doc

    async def delete(self, id: int) -> None:
        """
        Delete a document by ID.

        First get the document, then delete it.
        """
        logger.info(f"Deleting document with id={id}")

        # Get the document
        statement = select(Document).where(Document.id == id)
        result = await self.session.execute(statement)
        db_doc = result.scalar_one_or_none()

        if not db_doc:
            logger.error(f"❌ Document not found: id={id}")
            raise NotFoundError(f"Document with id {id} not found")

        # Delete and commit
        await self.session.delete(db_doc)
        await self.session.commit()

        logger.info(f"✅ Document deleted: id={id}")

    async def search(self, query: str) -> SearchResult:
        """
        Search for documents by query.

        Searches in title and content using case-insensitive matching.
        """
        logger.info(f"Searching for: '{query}'")

        # Create select statement with case-insensitive search
        statement = (
            select(Document)
            .where(
                (func.lower(Document.title).contains(query.lower()))
                | (func.lower(Document.content).contains(query.lower()))
            )
            .order_by(Document.created_at.desc())
        )

        # Execute and get all results
        result = await self.session.execute(statement)
        documents = result.scalars().all()

        logger.info(f"✅ Found {len(documents)} document(s)")
        return SearchResult(matched_documents=list(documents))
