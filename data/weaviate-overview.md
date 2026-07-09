# Weaviate overview

Weaviate is an open source vector database. It stores objects together with
their vector embeddings, which lets you search by meaning rather than by exact
keywords. You can run it locally with Docker, self host it, or use the managed
cloud service.

## Modules

Weaviate uses a module system to add capabilities. Vectoriser modules such as
text2vec-transformers turn text into embeddings, and generative modules can
call a language model to produce grounded answers. This demo enables only the
text2vec-transformers module so that everything runs locally and for free.

## Storage and indexing

Each object lives in a collection with a defined set of properties. Weaviate
builds an HNSW index over the vectors for fast approximate nearest neighbour
search, and an inverted index over the properties for keyword search and
filtering. Having both indexes in one place is what makes hybrid search
straightforward.
