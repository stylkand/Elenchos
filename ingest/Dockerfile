FROM python:3.15-slim
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY elenchos_ingest ./elenchos_ingest
COPY sql ./sql
RUN useradd --system --no-create-home --uid 10001 app
USER app
CMD ["python", "-m", "elenchos_ingest.run"]
