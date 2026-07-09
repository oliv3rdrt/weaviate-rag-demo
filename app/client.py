"""Helpers for connecting to the local Weaviate instance."""

from __future__ import annotations

import weaviate

from . import config


def connect() -> weaviate.WeaviateClient:
    """Open a connection to the local Weaviate instance.

    Uses the REST port for schema and data operations and the gRPC port for
    queries, which is how the v4 client prefers to work.
    """
    return weaviate.connect_to_local(
        host=config.WEAVIATE_HOST,
        port=config.WEAVIATE_HTTP_PORT,
        grpc_port=config.WEAVIATE_GRPC_PORT,
    )
