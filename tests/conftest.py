"""Shared pytest fixtures"""

import pytest
from Python_Project.document_store import DocumentStore, Document


@pytest.fixture
def empty_store():
    """Provide an empty DocumentStore"""
    return DocumentStore()


@pytest.fixture
def populated_store():
    """Provide a DocumentStore with sample documents"""
    store = DocumentStore()
    doc1 = Document(
        id=1,
        title="Python OOP",
        content="Learn about classes and objects",
        tags=["python", "oop"]
    )
    doc2 = Document(
        id=2,
        title="Async Programming",
        content="Master async/await patterns",
        tags=["python", "async"]
    )
    doc3 = Document(
        id=3,
        title="Testing with Pytest",
        content="Write comprehensive unit tests",
        tags=["testing", "pytest"]
    )
    store.add(doc1)
    store.add(doc2)
    store.add(doc3)
    return store
