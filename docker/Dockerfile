# syntax=docker/dockerfile:1

# ============================================
# PolyBase MCP Server Dockerfile
# Multi-database adapter for PostgreSQL, MongoDB & MySQL
# ============================================

# Build argument for database type (postgres, mongodb, mysql)
ARG DB_TYPE=postgres

# Stage 1: Build stage with uv
FROM python:3.13-slim AS builder

WORKDIR /app

# Install uv for fast dependency resolution
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Create virtual environment and install deps
RUN uv sync --frozen --no-dev

# Stage 2: Runtime stage
FROM python:3.13-slim AS runtime

# Re-declare ARG after FROM to use it in this stage
ARG DB_TYPE

# Labels for Docker MCP Toolkit
LABEL org.opencontainers.image.title="PolyBase MCP Server"
LABEL org.opencontainers.image.description="Universal SQL Adapter for PostgreSQL, MongoDB & MySQL"
LABEL org.opencontainers.image.vendor="polybase"
LABEL ai.docker.mcp.compatible="true"

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash mcpuser

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy application code
COPY mcp_server/ ./mcp_server/

# Set environment
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"
ENV PYTHONUNBUFFERED=1
ENV UVICORN_HOST="0.0.0.0"
ENV FASTMCP_HOST="0.0.0.0"
ENV MCP_HOST="0.0.0.0"
ENV DB_TYPE=${DB_TYPE}

# Switch to non-root user
USER mcpuser

# Expose SSE port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import socket; s = socket.socket(); s.settimeout(2); s.connect(('localhost', 8000)); s.close()" || exit 1

CMD ["sh", "-c", "python -m mcp_server.main --db-type $DB_TYPE"]


