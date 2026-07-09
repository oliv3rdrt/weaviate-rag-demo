#!/usr/bin/env bash
#
# One command to run the whole demo:
#   1. create a Python virtual environment and install dependencies
#   2. start Weaviate and the local vectoriser with Docker
#   3. wait for Weaviate to be ready
#   4. ingest the sample docs
#   5. serve the hybrid search API
#
# The first run pulls Docker images and downloads the embedding model, so give
# it a few minutes. Later runs are quick because everything is cached.

set -euo pipefail
cd "$(dirname "$0")"

VENV=".venv"
HTTP_PORT="${WEAVIATE_HTTP_PORT:-8080}"

echo "==> Setting up the Python environment"
if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV"
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate"
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo "==> Starting Weaviate and the vectoriser"
docker compose up -d

echo "==> Waiting for Weaviate to be ready on port ${HTTP_PORT}"
for _ in $(seq 1 60); do
  if curl -sf "http://localhost:${HTTP_PORT}/v1/.well-known/ready" >/dev/null; then
    echo "    Weaviate is ready."
    break
  fi
  sleep 2
done

echo "==> Ingesting the sample docs"
python -m app.ingest

echo "==> Serving the API at http://localhost:8000 (Ctrl-C to stop)"
echo "    Try: curl 'http://localhost:8000/search?q=what+is+hybrid+search'"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
