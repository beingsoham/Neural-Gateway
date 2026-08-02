"""
Replays a realistic sequence of requests against the RUNNING gateway
(over real HTTP), so cache/prediction state gets built up exactly the
way it would from real usage. Run this before your demo instead of (or
in addition to) seed_demo_data.py, since it exercises the actual server
process rather than an in-memory script.

Usage:
  1. Start the gateway: uvicorn gateway.main:app --port 8000
  2. In another terminal: python -m scripts.simulate_traffic
"""

import asyncio
import httpx

GATEWAY_URL = "http://localhost:8000/gateway/request"

# A realistic-looking sequence: same intent worded differently (builds cache),
# and repeated A->B sequences (builds prediction confidence).
TRAFFIC_SCRIPT = [
    {"client_id": "demo-client-1", "text": "what's the weather in Tokyo"},
    {"client_id": "demo-client-1", "text": "convert 100 USD to EUR"},
    {"client_id": "demo-client-2", "text": "get weather for Tokyo"},          # near-duplicate -> cache hit
    {"client_id": "demo-client-2", "text": "convert 100 dollars to euros"},   # near-duplicate -> cache hit
    {"client_id": "demo-client-3", "text": "what's the weather in Tokyo"},
    {"client_id": "demo-client-3", "text": "convert 100 USD to EUR"},
    {"client_id": "demo-client-4", "text": "weather in Tokyo please"},
    {"client_id": "demo-client-4", "text": "convert 100 USD into EUR"},
]


async def run():
    async with httpx.AsyncClient(timeout=15) as client:
        for i, request_body in enumerate(TRAFFIC_SCRIPT, start=1):
            response = await client.post(GATEWAY_URL, json=request_body)
            result = response.json()
            print(f"[{i}/{len(TRAFFIC_SCRIPT)}] {request_body['text']!r} "
                  f"-> source={result.get('source')} latency={result.get('latency_ms')}ms")
            await asyncio.sleep(0.3)  # small gap so timestamps look realistic in the log


if __name__ == "__main__":
    asyncio.run(run())
