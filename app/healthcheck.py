import os
import urllib.request

port = os.environ.get("PORT", "8000")
# Fixed http://127.0.0.1 URL, so no file: or custom schemes are possible.
urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=2)  # nosec B310
