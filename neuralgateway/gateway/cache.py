"""
Semantic cache: "have I answered something like this recently?"

Stores every (request, response) pair as a vector. On a new request,
finds the closest stored vector - if it's close enough (within
CACHE_DISTANCE_THRESHOLD), returns the cached response instead of
hitting the real backend.

Uses FAISS's brute-force exact search (IndexFlatL2) - fine for the
hundreds-to-low-thousands of entries you'll see in a demo. No separate
DB server to run.
"""

import faiss
import numpy as np
from gateway.embeddings import EMBEDDING_DIM
from gateway.config import CACHE_DISTANCE_THRESHOLD

_index = faiss.IndexFlatL2(EMBEDDING_DIM)
_store: dict[int, dict] = {}  # maps index position -> {"request": ..., "response": ...}


def add_to_cache(vector: np.ndarray, request_data: dict, response_data: dict) -> None:
    position = _index.ntotal
    _index.add(np.array([vector]))
    _store[position] = {"request": request_data, "response": response_data}


def check_cache(vector: np.ndarray, threshold: float = None) -> dict | None:
    """Returns the cached response dict if a close-enough match exists, else None."""
    if _index.ntotal == 0:
        return None

    threshold = threshold if threshold is not None else CACHE_DISTANCE_THRESHOLD
    distances, indices = _index.search(np.array([vector]), k=1)
    best_distance = float(distances[0][0])
    best_position = int(indices[0][0])

    if best_distance < threshold:
        return _store[best_position]["response"]
    return None


def cache_size() -> int:
    return _index.ntotal


def reset_cache() -> None:
    """Useful for tests and for resetting state between demo runs."""
    global _index, _store
    _index = faiss.IndexFlatL2(EMBEDDING_DIM)
    _store = {}
