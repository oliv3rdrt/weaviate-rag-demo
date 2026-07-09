# Hybrid search

Hybrid search combines vector search with keyword search and merges the two
rankings into one. It is useful when a query has both a semantic intent and
specific terms, such as a product name or an error code, that must match
exactly.

## The alpha parameter

Weaviate exposes an alpha value between zero and one to control the blend. An
alpha of zero is pure keyword search using BM25, an alpha of one is pure vector
search, and a value in the middle balances the two. A good starting point is
0.5, then tune it against your own queries.

## Fusion and filters

The two result sets are combined with a fusion method. Relative score fusion
normalises each score before merging, which keeps one ranking from dominating.
On top of the blended search you can apply a hard filter on any property, for
example restricting results to a single source document, so keyword precision
and semantic recall work together.
