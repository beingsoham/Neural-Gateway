"""
Background job (NOT called on every request - too slow/expensive) that
looks at logged call sequences and asks the LLM to spot repeated patterns
worth turning into a single composite endpoint.

Run this on a timer (see main.py's startup event) or manually via the
/admin/detect-composites endpoint for a controlled demo moment.
"""

import json
from gateway.llm_client import call_llm_json

# In-memory log of (client_id, api_name) call sequences.
# main.py appends to this after every successful call.
_call_sequence_log: list[dict] = []

# Once the LLM proposes composites, they're stored here so /admin can show them.
_discovered_composites: list[dict] = []


def log_sequence_event(client_id: str, api_name: str, timestamp: float) -> None:
    _call_sequence_log.append({
        "client_id": client_id,
        "api": api_name,
        "timestamp": timestamp,
    })
    # keep the log bounded for a hackathon demo
    if len(_call_sequence_log) > 500:
        _call_sequence_log.pop(0)


async def detect_composite_opportunities() -> list[dict]:
    """
    Asks the LLM to find repeated 2+ call sequences in the log and propose
    composite endpoint definitions. Returns the list of proposals (also
    stored in _discovered_composites for the dashboard to display).
    """
    if len(_call_sequence_log) < 5:
        return []  # not enough data yet to find a pattern

    prompt = f"""Here is a chronological log of API calls made by clients:
{json.dumps(_call_sequence_log[-200:], indent=2)}

Identify any sequence of 2 or more API calls (by the same client_id, close
together in time) that repeats often enough to be worth combining into a
single composite endpoint.

Respond with ONLY a JSON list of proposals in this shape (empty list if none found):
[{{"composite_name": "<short_name>", "calls_combined": ["<api1>", "<api2>"], "occurrences": <int>, "reasoning": "<one sentence>"}}]
"""
    proposals = await call_llm_json(prompt)
    if isinstance(proposals, list):
        _discovered_composites.extend(proposals)
    return proposals


def get_discovered_composites() -> list[dict]:
    return _discovered_composites
