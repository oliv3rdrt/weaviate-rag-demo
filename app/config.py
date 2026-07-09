"""Configuration loaded from the environment (with sensible local defaults).

Values come from a local .env file if present. Nothing here is secret: the
whole stack runs locally, so the defaults are enough to get going.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from the project root, if it exists.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _get(name: str, default: str) -> str:
    """Return an env var, treating an empty string as unset."""
    value = os.getenv(name, "").strip()
    return value or default


WEAVIATE_HOST = _get("WEAVIATE_HOST", "localhost")
WEAVIATE_HTTP_PORT = int(_get("WEAVIATE_HTTP_PORT", "8080"))
WEAVIATE_GRPC_PORT = int(_get("WEAVIATE_GRPC_PORT", "50051"))

COLLECTION_NAME = _get("COLLECTION_NAME", "DocChunk")
DATA_DIR = PROJECT_ROOT / _get("DATA_DIR", "data")
