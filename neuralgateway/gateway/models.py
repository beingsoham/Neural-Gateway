"""
Shared data shapes used across the gateway. Keeping these in one file
means router.py, cache.py, and healing.py all agree on the same structure.
"""

from pydantic import BaseModel
from typing import Any, Optional


class RouteDecision(BaseModel):
    """What the LLM (or fallback logic) decided to do with a request."""
    api: str
    params: dict[str, Any]


class GatewayResponse(BaseModel):
    """What the gateway hands back to the client."""
    data: Any
    source: str          # "cache" | "backend" | "healed" | "stale-cache"
    api_used: Optional[str] = None
    latency_ms: Optional[float] = None
