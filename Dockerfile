FROM python:3.12-slim

ARG VERSION=dev
ARG COMMIT=unknown
ENV APP_VERSION=${VERSION} \
    APP_COMMIT=${COMMIT} \
    PYTHONUNBUFFERED=1

RUN useradd --system --no-create-home app
WORKDIR /srv
COPY app/server.py .
USER app

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"

CMD ["python", "server.py"]
