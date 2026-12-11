FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app

# Install dependencies first so Docker can cache this layer
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the app code (secrets are excluded by .dockerignore)
COPY . .

# Run as a non-root user
RUN useradd -m appuser && chown -R appuser /app
USER appuser

# Render provides $PORT at runtime (default 10000)
EXPOSE 10000
CMD ["sh", "-c", "streamlit run app.py --server.port ${PORT:-10000} --server.address 0.0.0.0 --server.headless true"]