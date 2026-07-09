# Running Weaviate locally

Running Weaviate on your own machine is the quickest way to learn it. With
Docker you can start the database and a local vectoriser together, load some
data, and query it within minutes, all without any cloud account.

## Docker Compose

A Compose file describes the services and how they connect. In this demo one
service is Weaviate and the other is the transformers inference container that
produces embeddings. Weaviate reaches the vectoriser over the internal Docker
network, so the model never leaves your machine.

## Ports and clients

Weaviate exposes a REST and GraphQL API on port 8080 and a gRPC API on port
50051. The v4 Python client uses REST for schema and imports and gRPC for
queries, which makes searches fast. Connecting is a single call to
connect_to_local once the containers are healthy.
