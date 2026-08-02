"""
Given a request, decides which backend API(s) it should hit and with
what parameters. This is the "LLM understands intent" step from the
architecture diagram.

Kept deliberately separate from cache.py - routing only runs on cache
misses, since it's the slower, costlier path.
"""

import json
from gateway.config import API_CATALOG
from gateway.llm_client import call_llm_json
from gateway.models import RouteDecision


def _build_routing_prompt(user_request: str) -> str:
    return f"""You are an API routing engine. Given the API catalog below and a
user request, decide which API to call and with what parameters extracted
from the request.

API catalog:
{json.dumps(API_CATALOG, indent=2)}

User request: "{user_request}"

Respond with ONLY a JSON object in this exact shape, no other text:
{{"api": "<name from catalog>", "params": {{"<param>": "<value>", ...}}}}

If the request needs multiple APIs called in sequence, respond with a JSON
list of such objects instead, in the order they should be called.
"""


async def route_intent(user_request: str) -> RouteDecision | list[RouteDecision]:
    prompt = _build_routing_prompt(user_request)
    result = await call_llm_json(prompt)

    if isinstance(result, list):
        return [RouteDecision(**item) for item in result]
    return RouteDecision(**result)
