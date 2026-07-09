# Retrieval augmented generation

Retrieval augmented generation, or RAG, grounds a language model in your own
data. Instead of relying on what a model memorised during training, you fetch
relevant passages at query time and pass them to the model as context. This
reduces made up answers and lets you cite sources.

## The retrieve then read pattern

The common pattern has two steps. First, retrieve: embed the question, search
the vector database, and collect the most relevant chunks. Second, read: hand
those chunks to a generator that writes an answer constrained to the supplied
context. Good retrieval is what makes the second step reliable.

## Chunking and citations

Documents are split into small chunks before they are stored, so retrieval can
return focused passages rather than whole files. Keeping the source file and
section alongside each chunk means every answer can point back to where it came
from, which is essential for trust and for debugging poor results.
