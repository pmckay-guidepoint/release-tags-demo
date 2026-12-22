"""A tiny HTTP service that reports which build is running where."""

import json
import os
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STARTED_AT = datetime.now(UTC).isoformat(timespec="seconds")


def build_info() -> dict:
    return {
        "app": "release-tags-demo",
        "version": os.environ.get("APP_VERSION", "dev"),
        "commit": os.environ.get("APP_COMMIT", "unknown"),
        "environment": os.environ.get("APP_ENV", "local"),
        "started_at": STARTED_AT,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802 (http.server naming)
        if self.path == "/healthz":
            self._send(200, {"status": "ok"})
        elif self.path == "/":
            self._send(200, build_info())
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        print(f"{self.address_string()} {format % args}", flush=True)


# The service runs in a container, so it must listen on all interfaces.
def make_server(host: str = "0.0.0.0", port: int = 8000) -> ThreadingHTTPServer:  # nosec B104
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    make_server(port=int(os.environ.get("PORT", "8000"))).serve_forever()
