# Backend: monitoreo sismico + API
FROM python:3.12-slim

# uv se copia desde su imagen oficial: no hace falta instalarlo con pip.
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    SISMO_DATA_DIR=/app/data \
    SISMO_LOCAL_AUDIO=0

WORKDIR /app

# Primero solo el manifiesto, para que la capa de dependencias quede cacheada.
COPY pyproject.toml README.md ./
RUN uv venv && uv pip install \
    "fastapi>=0.115" "uvicorn[standard]>=0.32" "httpx>=0.27" \
    "pydantic>=2.9" "typer>=0.15" "rich>=13.9"

COPY sismo_monitor ./sismo_monitor

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health').read()"

CMD ["uvicorn", "sismo_monitor.api:app", "--host", "0.0.0.0", "--port", "8000"]
