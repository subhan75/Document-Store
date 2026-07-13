# Document Store API

A professional-grade Python backend application demonstrating modern best practices: async/await, FastAPI, PostgreSQL, Docker, and comprehensive testing.

## Features

✨ **Core Features**
- RESTful API for document management (CRUD operations)
- Full-text search across documents
- Pydantic validation for request/response schemas
- Custom exception handling with structured error responses
- Request logging middleware

🚀 **Technical Stack**
- **Framework**: FastAPI (async-first web framework)
- **Database**: PostgreSQL with asyncpg (async driver)
- **ORM**: SQLAlchemy async (modern database queries)
- **Validation**: Pydantic v2
- **Testing**: pytest + respx (mocking HTTP)
- **Container**: Docker + docker-compose
- **CI/CD**: GitHub Actions

## Quick Start

### Using Docker (Recommended)

```bash
# Clone and enter directory
git clone <repo-url>
cd document-store

# Build and run with docker-compose
docker-compose up --build

# Server: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Start PostgreSQL (Docker)
docker run -d -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:15-alpine

# Run tests
pytest tests/ -v

# Start server
uvicorn app:app --reload
```

## API Endpoints

### Create Document
```http
POST /documents
{
  "title": "Python Best Practices",
  "content": "Content here...",
  "tags": ["python"]
}
```

### Get Document
```http
GET /documents/{id}
```

### Delete Document
```http
DELETE /documents/{id}
```

### Search Documents
```http
GET /documents/search?query=python
```

### Health Check
```http
GET /health
```

## Project Structure

```
document_store/
├── models.py                # Pydantic models
├── models_db.py             # SQLAlchemy ORM models
├── store.py                 # Business logic
├── database.py              # Database connection
├── config.py                # Settings
├── utils.py                 # Logging
└── exceptions.py            # Custom exceptions

app.py                        # FastAPI application
schemas.py                    # Request/response schemas
docker-compose.yml            # Multi-container setup
Dockerfile                    # Container image
pyproject.toml                # Dependencies
.github/workflows/ci.yml      # CI/CD pipeline
```

## Development

### Code Style

```bash
# Format with black
black .

# Lint with ruff
ruff check .
```

### Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest --cov=document_store tests/
```

### Docker Commands

```bash
# Build and start
docker-compose up --build

# Stop
docker-compose down

# View logs
docker-compose logs -f app
```

## Key Features

### Async/Await
- Non-blocking database operations
- Handles multiple concurrent requests
- Better performance and scalability

### Database Integration
- PostgreSQL with asyncpg
- SQLAlchemy ORM for type-safe queries
- Automatic schema initialization

### Error Handling
- Global exception handlers
- Structured JSON error responses
- Proper HTTP status codes

### Logging
- Request/response middleware
- Structured logging with levels
- Debug mode support

### Testing
- pytest for unit tests
- respx for HTTP mocking
- Coverage reporting

## Environment Variables

```env
LOG_LEVEL=INFO
DEBUG=false
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/document_store
```

## CI/CD Pipeline

GitHub Actions workflow runs on every push:
1. Code linting (black, ruff)
2. Unit tests with pytest
3. Coverage reporting

## Author

**Subhan Shaikh** - shaikhsubhan847@gmail.com

Professional Python backend development for interviews and production use.
