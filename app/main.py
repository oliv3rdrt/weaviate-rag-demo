"""A FastAPI service that runs hybrid search over the ingested chunks.

Hybrid search blends a vector (semantic) score with a BM25 keyword score, so
you get the best of both. On top of that you can pass a ``source`` value to
apply a hard keyword filter on the document a chunk came from.

The endpoint returns a short, extractive answer stitched together from the
top chunks, with every chunk cited so you can trace the answer back to its
source. No paid language model is involved; swapping in a local generator
(for example Ollama) is a small change noted in the README.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from weaviate.classes.query import Filter, HybridFusion, MetadataQuery

from . import config
from .client import connect

# How many characters of a chunk to show in a citation snippet.
SNIPPET_CHARS = 260


class Citation(BaseModel):
    n: int
    title: str
    source: str
    section: str
    score: float
    snippet: str


class SearchResponse(BaseModel):
    query: str
    answer: str
    citations: list[Citation]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Hold a single Weaviate client open for the life of the process."""
    app.state.client = connect()
    try:
        yield
    finally:
        app.state.client.close()


app = FastAPI(
    title="Weaviate RAG demo",
    description="Hybrid search over a small markdown knowledge base.",
    version="1.0.0",
    lifespan=lifespan,
)


def _snippet(text: str) -> str:
    """Trim a chunk to a short snippet, ending on a word boundary."""
    text = " ".join(text.split())
    if len(text) <= SNIPPET_CHARS:
        return text
    cut = text[:SNIPPET_CHARS].rsplit(" ", 1)[0]
    return f"{cut} ..."


def _synthesise_answer(objects) -> str:
    """Compose a cited answer from the highest ranked chunks.

    This is intentionally extractive: it quotes the leading sentences of the
    top chunks and tags each with its citation number. It keeps the demo free
    and fast while still showing the retrieve-then-ground pattern.
    """
    parts = []
    for i, obj in enumerate(objects[:3], start=1):
        parts.append(f"{_snippet(obj.properties['content'])} [{i}]")
    return " ".join(parts)


@app.get("/health")
def health() -> dict:
    """Report whether Weaviate is reachable and the collection is present."""
    client = app.state.client
    ready = client.is_ready()
    exists = client.collections.exists(config.COLLECTION_NAME)
    return {
        "weaviate_ready": ready,
        "collection": config.COLLECTION_NAME,
        "collection_exists": exists,
    }


@app.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., description="The natural language question."),
    source: str | None = Query(
        None,
        description="Optional keyword filter on the source file name, "
        "for example 'hybrid-search.md'.",
    ),
    k: int = Query(4, ge=1, le=20, description="Number of chunks to retrieve."),
    alpha: float = Query(
        0.5,
        ge=0.0,
        le=1.0,
        description="Hybrid weighting. 0 is pure keyword (BM25), "
        "1 is pure vector.",
    ),
) -> SearchResponse:
    client = app.state.client

    if not client.collections.exists(config.COLLECTION_NAME):
        raise HTTPException(
            status_code=503,
            detail=(
                f"Collection '{config.COLLECTION_NAME}' does not exist. "
                "Run 'python -m app.ingest' first."
            ),
        )

    collection = client.collections.get(config.COLLECTION_NAME)

    # Optional hard keyword filter on the source document.
    filters = Filter.by_property("source").like(f"*{source}*") if source else None

    response = collection.query.hybrid(
        query=q,
        alpha=alpha,
        fusion_type=HybridFusion.RELATIVE_SCORE,
        limit=k,
        filters=filters,
        return_metadata=MetadataQuery(score=True),
    )

    objects = response.objects
    if not objects:
        raise HTTPException(status_code=404, detail="No matching chunks found.")

    citations = [
        Citation(
            n=i,
            title=obj.properties["title"],
            source=obj.properties["source"],
            section=obj.properties["section"],
            score=round(obj.metadata.score or 0.0, 4),
            snippet=_snippet(obj.properties["content"]),
        )
        for i, obj in enumerate(objects, start=1)
    ]

    return SearchResponse(
        query=q,
        answer=_synthesise_answer(objects),
        citations=citations,
    )
