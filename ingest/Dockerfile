FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY elenchos_ingest ./elenchos_ingest
COPY sql ./sql
CMD ["python", "-m", "elenchos_ingest.run"]
