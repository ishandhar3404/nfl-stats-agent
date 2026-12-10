FROM python:3.12-slim

WORKDIR /app

# Install system dependencies if needed
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create non-root user and ensure write access to data cache directory
RUN useradd -u 1000 appuser && mkdir -p /app/data && chown -R appuser:appuser /app

# Copy application source
COPY --chown=appuser:appuser . .

USER appuser

# Expose port
EXPOSE 8080

# Run gunicorn production server with 1 worker
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "4", "app:app"]
