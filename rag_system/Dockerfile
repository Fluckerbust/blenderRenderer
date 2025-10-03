# Multi-stage Dockerfile for Blender Documentation RAG System
# Optimized for production deployment with minimal image size

# Stage 1: Build dependencies
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies for building
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements
COPY rag_system/requirements.txt .

# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Stage 2: Production image
FROM python:3.11-slim as production

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH" \
    RAG_API_HOST=0.0.0.0 \
    RAG_API_PORT=8000 \
    RAG_DB_PATH=/app/data \
    RAG_API_DOCS_PATH=/app/docs/api \
    RAG_MANUAL_DOCS_PATH=/app/docs/manual \
    RAG_EMBEDDING_MODEL=minilm \
    RAG_CHUNK_SIZE=768 \
    RAG_DEFAULT_TOP_K=10 \
    TRANSFORMERS_CACHE=/app/cache \
    HF_HOME=/app/cache

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Create app directory
WORKDIR /app

# Create necessary directories
RUN mkdir -p /app/data /app/docs/api /app/docs/manual /app/logs /app/cache

# Copy application code
COPY rag_system/*.py /app/rag_system/
COPY rag_system/requirements.txt /app/

# Create non-root user
RUN groupadd -r raguser && useradd -r -g raguser raguser && \
    chown -R raguser:raguser /app
USER raguser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:${RAG_API_PORT}/health || exit 1

# Expose port
EXPOSE ${RAG_API_PORT}

# Set working directory for rag_system
WORKDIR /app/rag_system

# Command to run the application
CMD ["python", "api_server.py"]
