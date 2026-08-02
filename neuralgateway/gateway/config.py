"""
Central config: what backend APIs exist, how they map to real URLs,
and the tunable thresholds that control caching/prediction behavior.

This is the file you edit most during the hackathon - add a new backend
API here and the rest of the gateway picks it up automatically.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --- Tunable thresholds (read from .env, with safe defaults) ---
CACHE_DISTANCE_THRESHOLD = float(os.getenv("CACHE_DISTANCE_THRESHOLD", 0.15))
PREDICTION_THRESHOLD = float(os.getenv("PREDICTION_THRESHOLD", 0.7))
GATEWAY_PORT = int(os.getenv("GATEWAY_PORT", 8000))

# --- API catalog ---
# This is what the LLM sees when deciding how to route a request.
# "name" must be unique. "base_url" + "path_template" define the real call.
API_CATALOG = [
    {
        "name": "get_weather",
        "description": "Returns current weather conditions for a given city",
        "params": ["city"],
        "base_url": "https://api.open-meteo.com/v1",
        "path_template": "/forecast",
    },
    {
        "name": "convert_currency",
        "description": "Converts an amount of money from one currency to another",
        "params": ["amount", "from_currency", "to_currency"],
        "base_url": "https://api.frankfurter.app",
        "path_template": "/latest",
    },
    {
        "name": "get_user",
        "description": "Returns mock user profile data by user id",
        "params": ["user_id"],
        "base_url": "https://jsonplaceholder.typicode.com",
        "path_template": "/users/{user_id}",
    },
]

# --- Fallback map for self-healing ---
# If a call to "name" fails and can't be retried, try "fallback" instead.
# Leave empty for APIs with no reasonable fallback (self-healing will fall
# back to serving stale cache or failing gracefully).
FALLBACK_MAP = {
    # "get_weather": "get_weather_backup",
}

# --- Timeouts for self-healing retry logic (seconds) ---
FIRST_ATTEMPT_TIMEOUT = 3
RETRY_ATTEMPT_TIMEOUT = 8
