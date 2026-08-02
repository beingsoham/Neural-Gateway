"""
Run this BEFORE your live demo to pre-populate the cache and prediction
tables with realistic-looking history. This is your insurance policy:
if live traffic doesn't behave exactly as hoped on stage, the system
already has enough learned history to show cache hits and predictions
working correctly.

Usage: python -m scripts.seed_demo_data
(run from the project root, gateway server does not need to be running)
"""

import asyncio
from gateway.embeddings import embed, request_to_text
from gateway.cache import add_to_cache
from gateway.prediction import log_call

# Pairs of (request text, fake response) to pre-load into the semantic cache.
SEED_CACHE_ENTRIES = [
    ("what's the weather in Tokyo", {"api": "get_weather", "temp_c": 24, "condition": "clear"}),
    ("get weather for Tokyo", {"api": "get_weather", "temp_c": 24, "condition": "clear"}),
    ("convert 100 USD to EUR", {"api": "convert_currency", "amount": 91.2, "currency": "EUR"}),
    ("get profile for user 3", {"api": "get_user", "id": 3, "name": "Clementine Bauch"}),
]

# Sequence of (client_id, api_name) to pre-load into the prediction transition table,
# so the "after weather, currency conversion follows" pattern already has history.
SEED_TRANSITIONS = [
    ("demo-client-1", "get_weather"),
    ("demo-client-1", "convert_currency"),
    ("demo-client-2", "get_weather"),
    ("demo-client-2", "convert_currency"),
    ("demo-client-3", "get_weather"),
    ("demo-client-3", "convert_currency"),
    ("demo-client-4", "get_weather"),
    ("demo-client-4", "convert_currency"),
]


def seed_cache():
    for text, response in SEED_CACHE_ENTRIES:
        vector = embed(request_to_text(text, {}))
        add_to_cache(vector, {"text": text}, response)
    print(f"Seeded {len(SEED_CACHE_ENTRIES)} cache entries.")


def seed_predictions():
    for client_id, api_name in SEED_TRANSITIONS:
        log_call(client_id, api_name)
    print(f"Seeded {len(SEED_TRANSITIONS)} transition events.")


if __name__ == "__main__":
    seed_cache()
    seed_predictions()
    print("Demo data seeded. Note: this seeds the in-memory state of THIS process only - "
          "for a real demo, seed on gateway startup or replay via simulate_traffic.py "
          "against the running server instead.")
