FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends     ffmpeg curl ca-certificates &&     rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install deps
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt
# код + alembic.ini
COPY app ./app
COPY alembic.ini ./alembic.ini
COPY docker/healthcheck.sh /usr/local/bin/healthcheck.sh
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /usr/local/bin/healthcheck.sh /entrypoint.sh

EXPOSE 8000
ENTRYPOINT ["/entrypoint.sh"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
