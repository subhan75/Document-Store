FROM python:3.11-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY README.md .
COPY app.py .
COPY schemas.py .
COPY document_store/ ./document_store/

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Expose port
EXPOSE 8000

# Run the application with auto-reload disabled in production
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]


