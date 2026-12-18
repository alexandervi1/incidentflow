FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# TODO(Kevin): reemplazar por COPY requirements.txt + pip install -r requirements.txt cuando exista
RUN pip install --no-cache-dir \
    fastapi \
    "uvicorn[standard]" \
    psycopg2-binary

COPY . /app

EXPOSE 8000

# TODO(Kevin): confirmar entrypoint (app.main:app o main:app)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
