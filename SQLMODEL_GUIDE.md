# SQLModel Implementation Guide

## What is SQLModel?

SQLModel combines the best of both worlds:
- **Pydantic**: Automatic validation & JSON serialization
- **SQLAlchemy**: Powerful ORM for database queries

Result: **One model definition** that works for everything!

---

## Before vs After

### asyncpg (What You Had)
```python
# Manual SQL
row = await conn.fetchrow(
    "INSERT INTO documents (title, content) VALUES ($1, $2)",
    title, content
)
```
❌ No validation, no type hints, manual SQL

### SQLModel (What You Have Now)
```python
class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    content: str

# Use it
doc = Document(title="Test", content="...")  # ✅ Validated!
session.add(doc)
await session.commit()
```

✅ Validation + ORM + Type hints + Database table

---

## Single Model Definition

### The Magic: One Class, Four Jobs

```python
class Document(SQLModel, table=True):
    """
    This single class is:
    1. Database model (table=True)
    2. Pydantic model (validates)
    3. API response model (FastAPI uses it)
    4. Request body (automatic validation)
    """
    
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)  # Database index
    content: str
    tags: List[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Before:** You needed:
- Pydantic model for validation
- ORM model for database
- API response schema

**Now:** One model does it all!

---

## How It Works in Practice

### Creating a Document

```python
@app.post("/documents", response_model=DocumentResponse)
async def create_document(
    doc: DocumentCreate,  # ✅ Pydantic validates
    session: AsyncSession = Depends(get_session)
):
    # Create database object
    db_doc = Document(
        title=doc.title,
        content=doc.content,
        tags=doc.tags
    )
    
    # Save to database
    session.add(db_doc)
    await session.commit()
    await session.refresh(db_doc)  # Get ID
    
    return db_doc  # ✅ Automatic JSON serialization
```

### Querying a Document

```python
async def get(self, id: int) -> Document:
    # Type-safe query
    statement = select(Document).where(Document.id == id)
    
    result = await self.session.execute(statement)
    db_doc = result.scalar_one_or_none()
    
    if not db_doc:
        raise NotFoundError(f"Document {id} not found")
    
    return db_doc  # ✅ Typed as Document
```

### Searching Documents

```python
async def search(self, query: str) -> SearchResult:
    # Database-level search (fast!)
    statement = (
        select(Document)
        .where(
            (func.lower(Document.title).contains(query.lower()))
            | (func.lower(Document.content).contains(query.lower()))
        )
        .order_by(Document.created_at.desc())
    )
    
    result = await self.session.execute(statement)
    documents = result.scalars().all()
    
    return SearchResult(matched_documents=documents)
```

---

## Architecture Diagram

```
User Request
    ↓
FastAPI Endpoint (type hints!)
    ↓
Pydantic Validation (automatic from SQLModel)
    ↓
DocumentStore (business logic)
    ↓
SQLModel ORM (converts to SQL)
    ↓
asyncpg (async database driver)
    ↓
PostgreSQL Database
    ↓
Document object (back as SQLModel)
    ↓
FastAPI JSON Response (automatic serialization)
```

---

## Key SQLModel Features

### 1. Automatic Database Schema Creation

```python
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
```

Creates this automatically:
```sql
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    tags TEXT[] DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### 2. Automatic Validation

```python
# Valid - passes validation
doc = Document(title="Test", content="Content")  # ✅

# Invalid - fails validation
doc = Document(title="", content="")  # ❌ title validator rejects empty
```

### 3. Type Hints Everywhere

```python
# IDE knows db_doc is a Document
db_doc = await store.get(1)
print(db_doc.title)  # ✅ IDE autocomplete works!
print(db_doc.created_at)  # ✅ Also autocomplete!
```

### 4. Dependency Injection

```python
# FastAPI automatically manages session lifecycle
@app.get("/documents/{id}")
async def get_document(
    id: int,
    session: AsyncSession = Depends(get_session),  # ✅ Injected
):
    store = DocumentStore(session)
    return await store.get(id)
```

---

## Comparison: asyncpg vs SQLModel

| Feature | asyncpg | SQLModel |
|---------|---------|----------|
| **Validation** | Manual | Automatic |
| **Type Hints** | Manual SQL | Type-safe ORM |
| **SQL Queries** | Write manually | Use ORM |
| **Boilerplate** | Many models | One model |
| **Learning Curve** | Steep (SQL needed) | Gentle |
| **Production Ready** | Yes | Yes ✨ |
| **IDE Support** | Poor | Excellent |

---

## Production Readiness

SQLModel is production-ready because:

✅ **Built on SQLAlchemy 2.0** (industry standard)
✅ **Pydantic validation** (battle-tested)
✅ **Async/await support** (non-blocking)
✅ **Strong typing** (catch errors early)
✅ **Multiple database support** (PostgreSQL, MySQL, SQLite)
✅ **Used in production** (by many companies)

---

## Interview Talking Points

Now you can discuss:

1. **"I use SQLModel which combines Pydantic validation with SQLAlchemy ORM"**
2. **"Single model definition reduces boilerplate and errors"**
3. **"Automatic validation on all inputs"**
4. **"Type-safe queries with IDE autocomplete"**
5. **"Built-in async/await support"**
6. **"Database schema created automatically from models"**

---

## Summary

SQLModel is the **sweet spot** for production Python code:

- ✅ Professional (SQLAlchemy + Pydantic)
- ✅ Beginner-friendly (simpler than raw SQLAlchemy)
- ✅ Modern (async/await native)
- ✅ Type-safe (IDE support excellent)
- ✅ Validation-first (Pydantic built-in)

**You now have production-grade code!** 🎉
