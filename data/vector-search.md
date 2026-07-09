# Vector search and embeddings

Vector search represents each piece of text as a list of numbers called an
embedding. Texts with similar meaning end up close together in the vector
space, so searching becomes a question of finding the nearest vectors to the
query.

## Embedding models

An embedding model is trained to place related sentences near one another. This
demo uses a small sentence-transformers model, multi-qa-MiniLM-L6-cos-v1, which
is tuned for question answering and retrieval. It runs on the CPU, so no GPU is
needed and no external service is called.

## Distance metrics

Similarity is measured with a distance metric. Cosine distance is the common
choice because it compares the direction of two vectors rather than their
length. A smaller distance means the two texts are more alike, which is exactly
what a retrieval system wants when ranking results.
