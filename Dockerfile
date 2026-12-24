FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.8.13 /uv /uvx /bin/

WORKDIR /code

COPY pyproject.toml uv.lock README.md LICENSE ./

COPY app ./app
COPY config ./config
COPY data/lending-loan ./data/lending-loan

ENV UV_HTTP_TIMEOUT=300

RUN uv sync --frozen --no-dev

EXPOSE 8080

CMD ["uv", "run", "--no-sync", "uvicorn", "app.fast_api_app:app", "--host", "0.0.0.0", "--port", "8080"]