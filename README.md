# weaviate-rag-demo

A tiny, fully local RAG demo: hybrid search over a markdown knowledge base with
Weaviate, cited answers, and not a single paid API key.

## What it does

It stands up [Weaviate](https://docs.weaviate.io/weaviate/quickstart/local) and a
local embedding model with Docker, loads a handful of markdown docs into a
collection, and serves a FastAPI endpoint that runs hybrid search (semantic plus
keyword) and returns a short answer with the source chunks cited.

Everything runs on your machine. The embeddings come from a small
sentence-transformers model in a container, so nothing calls an external service
and it stays free forever.

The moving parts:

- `docker-compose.yml` starts Weaviate plus a `text2vec-transformers` vectoriser.
- `app/ingest.py` chunks the markdown in `data/` and loads it into a collection.
- `app/main.py` exposes `GET /search`, which blends vector and keyword search,
  applies an optional filter on the source document, and cites what it used.

## Setup

You need Docker (with Compose) and Python 3.10 or newer. Nothing else.

Optionally, copy the example environment file. The defaults already match the
Compose file, so this is only needed if you change ports or names:

```bash
cp .env.example .env
```

## Run

One command does the lot: it creates a virtual environment, installs the Python
dependencies, starts the containers, waits for Weaviate, ingests the docs, and
serves the API.

```bash
./run.sh
```

The first run pulls the Docker images and downloads the embedding model, so give
it a few minutes. Later runs start in seconds because everything is cached.

Once it is up, query it:

```bash
# Plain hybrid search
curl "http://localhost:8000/search?q=what+is+hybrid+search"

# Lean on semantic similarity (alpha 1 is pure vector, 0 is pure keyword)
curl "http://localhost:8000/search?q=how+do+I+ground+a+model+in+my+own+data&alpha=0.9"

# Add a hard keyword filter on the source document
curl "http://localhost:8000/search?q=distance+metric&source=vector-search.md"
```

Each response contains the query, a short extractive answer with `[n]` markers,
and a `citations` list giving the title, source file, section, and relevance
score for every chunk. Interactive API docs are at
`http://localhost:8000/docs`.

To stop and tidy up:

```bash
docker compose down        # stop the containers
docker compose down -v     # also remove the stored data
```

### Running the steps by hand

If you would rather not use `run.sh`:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d
python -m app.ingest
uvicorn app.main:app --reload
```

## Notes on the developer experience

The v4 Python client is the part that made this pleasant to build. Defining the
collection is plain Python with typed config helpers, and because the
`text2vec-transformers` module vectorises the `content` property for you, there
is no embedding code to write or maintain on the client side. Hybrid search is a
single `collection.query.hybrid(...)` call with an `alpha` dial for the
semantic-versus-keyword balance and a `filters` argument for hard constraints,
so the retrieval logic in `app/main.py` stays short and readable.

The one thing worth flagging is the first run. Pulling the transformers
inference image and loading the model takes a few minutes, which is easy to
mistake for a hang, so `run.sh` polls the readiness endpoint before it ingests.
After that the loop is fast: edit a doc, re-run the ingest, and query again. The
answer here is deliberately extractive to keep the demo free and quick. Weaviate
also ships generative modules, so swapping in a local generator such as Ollama
to write the answer from the retrieved chunks would be a small, natural next
step.
