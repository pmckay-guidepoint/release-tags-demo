#!/usr/bin/env bash
# Replace the running container for one environment with the given image.
# Usage: scripts/deploy.sh <container-name> <image:tag> <host-port> <environment>
set -euo pipefail

name="${1:?container name}"
image="${2:?image reference}"
port="${3:?host port}"
env_name="${4:?environment name}"

docker pull "$image"
docker rm -f "$name" >/dev/null 2>&1 || true
docker run -d \
  --name "$name" \
  --restart unless-stopped \
  -p "127.0.0.1:${port}:8000" \
  -e APP_ENV="$env_name" \
  "$image"

for _ in $(seq 1 20); do
  if curl -fsS "http://127.0.0.1:${port}/healthz" >/dev/null; then
    echo "$name is healthy:"
    curl -fsS "http://127.0.0.1:${port}/"
    echo
    exit 0
  fi
  sleep 1
done

echo "$name did not become healthy. Logs:" >&2
docker logs "$name" >&2
exit 1
