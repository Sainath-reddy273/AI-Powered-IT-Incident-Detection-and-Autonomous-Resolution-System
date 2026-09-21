# ==============================================================================
# Multi-Stage Production Dockerfile for AIOps Incident Detection & Resolution System
# ==============================================================================

# Stage 1: Build Dependencies
FROM python:3.11-slim AS builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Production Runtime
FROM python:3.11-slim AS runtime

# Create non-root user for enterprise security
RUN groupadd -g 10001 aiops && \
    useradd -u 10001 -g aiops -s /bin/bash -m aiops

WORKDIR /app

# Copy installed Python packages from builder
COPY --from=builder /root/.local /home/aiops/.local
ENV PATH=/home/aiops/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy project source code and assets
COPY --chown=aiops:aiops . /app

USER aiops

EXPOSE 8000 8501

ENTRYPOINT ["python"]
CMD ["api_server.py"]
