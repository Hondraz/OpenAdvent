FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8090 \
    DATA_DIR=/data

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py index.html app.js app.css icon.svg ./

RUN useradd --system --no-create-home --uid 10001 openadvent \
    && mkdir -p /data \
    && chown -R openadvent:openadvent /app /data

USER openadvent

VOLUME ["/data"]
EXPOSE 8090

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8090')+'/api/auth', timeout=4)" || exit 1

CMD ["python", "app.py"]
