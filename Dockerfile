FROM python:3.12-slim

ARG VERSION=dev
ARG COMMIT=unknown
ENV APP_VERSION=${VERSION} \
    APP_COMMIT=${COMMIT} \
    PYTHONUNBUFFERED=1

RUN useradd --system --no-create-home app
WORKDIR /srv
COPY app/server.py app/healthcheck.py ./
USER app

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD ["python", "healthcheck.py"]

CMD ["python", "server.py"]
