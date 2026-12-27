FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=120 --retries 5 -r requirements.txt

COPY . .

RUN chmod +x docker-entrypoint.sh

# Create data volume mount point for optional manual translation CSVs
RUN mkdir -p /data

EXPOSE 8100

# Use python urllib instead of curl — no extra apt-get install needed
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8100/health')" || exit 1

ENTRYPOINT ["./docker-entrypoint.sh"]
