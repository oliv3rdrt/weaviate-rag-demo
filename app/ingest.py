"""Load the markdown docs in ``data/`` into a Weaviate collection.

Run it with::

    python -m app.ingest

It recreates the collection each time so the demo is repeatable.
"""

from __future__ import annotations

import sys

from . import config
from .chunking import chunk_markdown
from .client import connect
from .schema import create_collection


def load_chunks():
    """Read every markdown file in the data directory and chunk it."""
    files = sorted(config.DATA_DIR.glob("*.md"))
    if not files:
        raise SystemExit(f"No markdown files found in {config.DATA_DIR}")

    chunks = []
    for path in files:
        chunks.extend(chunk_markdown(path.read_text(encoding="utf-8"), path.name))
    return files, chunks


def main() -> None:
    files, chunks = load_chunks()
    print(f"Read {len(files)} document(s), produced {len(chunks)} chunk(s).")

    client = connect()
    try:
        collection = create_collection(client, reset=True)

        # A dynamic batch lets the client size requests automatically.
        with collection.batch.dynamic() as batch:
            for chunk in chunks:
                batch.add_object(
                    properties={
                        "content": chunk.content,
                        "title": chunk.title,
                        "source": chunk.source,
                        "section": chunk.section,
                    }
                )

        failed = collection.batch.failed_objects
        if failed:
            print(f"Failed to import {len(failed)} object(s):", file=sys.stderr)
            print(failed[0], file=sys.stderr)
            raise SystemExit(1)

        count = collection.aggregate.over_all(total_count=True).total_count
        print(f"Ingested {count} chunk(s) into '{config.COLLECTION_NAME}'.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
