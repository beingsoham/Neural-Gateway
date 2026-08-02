"""
Tracks which API call tends to follow which other call, per client, and
prefetches the predicted next call in the background before it's asked for.

Deliberately simple - just counting transitions (a first-order Markov
chain). No ML library needed, and it's easy to explain live: "after A,
B follows 85% of the time, so we already fetched B."
"""

import asyncio
from collections import defaultdict
from gateway.config import PREDICTION_THRESHOLD
from gateway.backends import call_backend

# transition_counts["get_weather"]["convert_currency"] = 7  (etc.)
_transition_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
_last_call_per_client: dict[str, str] = {}

# prefetch_cache holds results fetched speculatively, keyed by api_name
_prefetch_cache: dict[str, dict] = {}


def log_call(client_id: str, api_name: str) -> None:
    """Call this after every successful request to update the transition table."""
    previous = _last_call_per_client.get(client_id)
    if previous:
        _transition_counts[previous][api_name] += 1
    _last_call_per_client[client_id] = api_name


def predict_next(api_name: str) -> str | None:
    """Returns the most likely next API call after `api_name`, if confident enough."""
    options = _transition_counts.get(api_name)
    if not options:
        return None
    total = sum(options.values())
    best_api, best_count = max(options.items(), key=lambda item: item[1])
    confidence = best_count / total
    return best_api if confidence >= PREDICTION_THRESHOLD else None


async def maybe_prefetch(api_name: str, params: dict) -> None:
    """
    Fire-and-forget: if there's a confident prediction for what comes next,
    fetch it now and stash it so a real cache lookup can find it later.
    Does NOT block the current request - runs as a background task.
    """
    predicted_api = predict_next(api_name)
    if predicted_api is None:
        return

    async def _do_prefetch():
        try:
            data = await call_backend(predicted_api, params, timeout=5)
            _prefetch_cache[predicted_api] = data
        except Exception:
            pass  # prefetch failures are non-critical - just skip silently

    asyncio.create_task(_do_prefetch())


def get_prefetched(api_name: str) -> dict | None:
    """Check (and consume) a prefetched result before falling through to a real call."""
    return _prefetch_cache.pop(api_name, None)
