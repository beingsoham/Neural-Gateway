"""
Wraps backend calls with a recovery ladder:
1. Try the call with a short timeout.
2. On timeout, retry once with a longer timeout.
3. On any other failure, try a registered fallback API if one exists.
4. If nothing works, serve the last known good cached response (flagged stale).
5. If there's no stale cache either, raise - and let anomaly.py log it.

Each step is intentionally simple and inspectable - during a demo you want
to be able to say exactly which step kicked in and why.
"""

import asyncio
import httpx
from gateway.backends import call_backend
from gateway.config import FALLBACK_MAP, FIRST_ATTEMPT_TIMEOUT, RETRY_ATTEMPT_TIMEOUT
from gateway.cache import _store  # read-only lookup for "last known good"


async def call_with_healing(api_name: str, params: dict) -> dict:
    """Returns dict: {"data": ..., "source": "backend"|"healed-retry"|"healed-fallback"|"stale-cache"}"""

    # Attempt 1: normal call, short timeout
    try:
        data = await call_backend(api_name, params, timeout=FIRST_ATTEMPT_TIMEOUT)
        return {"data": data, "source": "backend"}
    except httpx.TimeoutException:
        pass  # fall through to retry
    except Exception:
        pass  # fall through to fallback/stale logic below

    # Attempt 2: retry with a longer timeout (handles transient slowness)
    try:
        data = await call_backend(api_name, params, timeout=RETRY_ATTEMPT_TIMEOUT)
        return {"data": data, "source": "healed-retry"}
    except Exception:
        pass

    # Attempt 3: registered fallback API
    fallback_name = FALLBACK_MAP.get(api_name)
    if fallback_name:
        try:
            data = await call_backend(fallback_name, params, timeout=FIRST_ATTEMPT_TIMEOUT)
            return {"data": data, "source": "healed-fallback"}
        except Exception:
            pass

    # Attempt 4: serve last known good cached response for this exact api_name
    for entry in reversed(list(_store.values())):
        if entry["request"].get("api") == api_name:
            return {"data": entry["response"], "source": "stale-cache"}

    # Nothing worked - let the caller decide how to fail (and log the anomaly)
    raise RuntimeError(f"All healing attempts exhausted for API '{api_name}'")
