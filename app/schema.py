"""Collection definition for the document chunks.

A single collection holds one object per chunk. Weaviate vectorises the
``content`` property automatically using the text2vec-transformers module,
so we never handle embeddings by hand.
"""

from __future__ import annotations

import weaviate
from weaviate.classes.config import Configure, DataType, Property

from . import config

# Only the chunk text feeds the embedding model; the other properties are
# metadata used for citations and keyword filtering.
_VECTOR_SOURCE = ["content"]


def create_collection(client: weaviate.WeaviateClient, *, reset: bool = False):
    """Create the chunk collection, optionally deleting an existing one first.

    Returns the collection handle either way.
    """
    name = config.COLLECTION_NAME

    if reset and client.collections.exists(name):
        client.collections.delete(name)

    if not client.collections.exists(name):
        client.collections.create(
            name=name,
            # Embed the chunk text with the local transformers module.
            vector_config=Configure.Vectors.text2vec_transformers(
                source_properties=_VECTOR_SOURCE,
            ),
            properties=[
                Property(name="content", data_type=DataType.TEXT),
                Property(name="title", data_type=DataType.TEXT),
                Property(name="source", data_type=DataType.TEXT),
                Property(name="section", data_type=DataType.TEXT),
            ],
        )

    return client.collections.get(name)
