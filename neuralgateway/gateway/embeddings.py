"""
Turns text into a vector (a list of numbers) that captures its meaning.
Two requests worded differently but meaning the same thing will produce
vectors that sit close together in space - that's what makes semantic
caching possible in cache.py.

Uses a small local model so there's no API key, no rate limit, and no
network dependency during your demo.
"""

from sentence_transformers import SentenceTransformer
import numpy as np

_model = SentenceTransformer("all-MiniLM-L6-v2")  # loads once at import time
EMBEDDING_DIM = 384  # matches the model above - used by cache.py to size the index


def embed(text: str) -> np.ndarray:
    """Return a 384-dim float32 vector representing the meaning of `text`."""
    vector = _model.encode(text)
    return vector.astype("float32")


def request_to_text(path: str, body: dict) -> str:
    """
    Normalizes a request into a single string worth embedding.
    Sorting the body keys means {"a":1,"b":2} and {"b":2,"a":1} embed
    identically, since dict key order shouldn't change meaning.
    """
    sorted_body = {k: body[k] for k in sorted(body)} if body else {}
    return f"{path} {sorted_body}"
