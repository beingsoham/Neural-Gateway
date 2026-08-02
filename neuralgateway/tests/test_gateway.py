"""
Basic smoke tests for the parts of the gateway that don't require live
network calls or an LLM key - the cache and prediction logic.

Run with: pytest tests/
"""

import pytest
from gateway.embeddings import embed, request_to_text
from gateway.cache import add_to_cache, check_cache, reset_cache, cache_size
from gateway.prediction import log_call, predict_next, _transition_counts


def setup_function():
    reset_cache()
    _transition_counts.clear()


def test_cache_exact_match_hits():
    vector = embed(request_to_text("what's the weather in Tokyo", {}))
    add_to_cache(vector, {"text": "what's the weather in Tokyo"}, {"temp_c": 24})

    same_vector = embed(request_to_text("what's the weather in Tokyo", {}))
    result = check_cache(same_vector)
    assert result == {"temp_c": 24}


def test_cache_semantic_near_duplicate_hits():
    vector = embed(request_to_text("what's the weather in Tokyo", {}))
    add_to_cache(vector, {"text": "what's the weather in Tokyo"}, {"temp_c": 24})

    similar_vector = embed(request_to_text("get weather for Tokyo", {}))
    result = check_cache(similar_vector, threshold=0.3)
    assert result == {"temp_c": 24}


def test_cache_unrelated_request_misses():
    vector = embed(request_to_text("what's the weather in Tokyo", {}))
    add_to_cache(vector, {"text": "what's the weather in Tokyo"}, {"temp_c": 24})

    unrelated_vector = embed(request_to_text("convert 100 USD to EUR", {}))
    result = check_cache(unrelated_vector, threshold=0.1)
    assert result is None


def test_prediction_learns_transition_after_enough_repeats():
    for _ in range(5):
        client = "test-client"
        log_call(client, "get_weather")
        log_call(client, "convert_currency")
        # reset _last_call_per_client indirectly by using a new client id next loop
    assert predict_next("get_weather") == "convert_currency"


def test_prediction_returns_none_without_enough_confidence():
    log_call("c1", "get_weather")
    log_call("c1", "convert_currency")
    log_call("c2", "get_weather")
    log_call("c2", "get_user")  # different outcome, splits confidence
    assert predict_next("get_weather") is None
