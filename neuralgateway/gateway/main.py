"""
NeuralGateway entry point.

Request lifecycle:
  1. Embed the incoming request -> check semantic cache -> return if hit.
  2. Cache miss -> ask the LLM router which backend API(s) this maps to.
  3. Call the backend, wrapped in self-healing logic.
  4. Store the result in the semantic cache for future requests.
  5. Log the call for prediction (next-call forecasting) and composite
     detection, and kick off any confident prefetch in the background.
  6. Log latency for anomaly detection.

Run with: uvicorn gateway.main:app --reload --port 8000
"""

import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from gateway.config import GATEWAY_PORT
from gateway.embeddings import embed, request_to_text
from gateway.cache import check_cache, add_to_cache, cache_size
from gateway.router import route_intent
from gateway.healing import call_with_healing
from gateway.prediction import log_call, maybe_prefetch, get_prefetched
from gateway.composite import log_sequence_event, detect_composite_opportunities, get_discovered_composites
from gateway.anomaly import log_latency, get_recent_anomalies, get_stats_summary
from gateway.db import init_db, log_request, get_recent_requests

app = FastAPI(title="NeuralGateway")

# Allow the dashboard (running on a different port) to hit /metrics etc.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.post("/gateway/request")
async def gateway_handler(request: Request):
    """
    The main entry point clients call. Body shape:
    {"client_id": "demo-client-1", "text": "what's the weather in Tokyo"}

    The gateway figures out everything else - no need to know which
    backend API actually serves this.
    """
    start = time.perf_counter()
    body = await request.json()
    client_id = body.get("client_id", "anonymous")
    user_text = body["text"]

    # --- Step 1: semantic cache check ---
    vector = embed(request_to_text(user_text, {}))
    cached = check_cache(vector)
    if cached is not None:
        latency_ms = (time.perf_counter() - start) * 1000
        log_request(client_id, cached.get("api"), "cache", latency_ms, False)
        return {"data": cached, "source": "cache", "latency_ms": round(latency_ms, 1)}

    # --- Step 2: figure out which backend API(s) to call ---
    decision = await route_intent(user_text)
    decisions = decision if isinstance(decision, list) else [decision]

    results = []
    for d in decisions:
        # check if prediction already prefetched this in the background
        prefetched = get_prefetched(d.api)
        if prefetched is not None:
            result = {"data": prefetched, "source": "prefetched"}
        else:
            result = await call_with_healing(d.api, d.params)

        results.append({"api": d.api, **result})

        # --- Step 4/5: store, log, predict ---
        add_to_cache(vector, {"api": d.api, "params": d.params}, result["data"])
        log_call(client_id, d.api)
        log_sequence_event(client_id, d.api, time.time())
        await maybe_prefetch(d.api, d.params)

    latency_ms = (time.perf_counter() - start) * 1000
    is_anomalous = log_latency(decisions[-1].api, latency_ms)

    for r in results:
        log_request(client_id, r["api"], r["source"], latency_ms, is_anomalous)

    return {
        "data": results if len(results) > 1 else results[0]["data"],
        "source": results[-1]["source"],
        "latency_ms": round(latency_ms, 1),
        "anomaly_flagged": is_anomalous,
    }


@app.get("/metrics")
def metrics():
    """Feeds the dashboard: cache size, latency stats, recent anomalies/requests."""
    return {
        "cache_size": cache_size(),
        "stats_by_api": get_stats_summary(),
        "recent_anomalies": get_recent_anomalies(),
        "recent_requests": get_recent_requests(limit=30),
        "discovered_composites": get_discovered_composites(),
    }


@app.post("/admin/detect-composites")
async def trigger_composite_detection():
    """Manually trigger the composite-detection LLM pass - good for a controlled demo moment."""
    proposals = await detect_composite_opportunities()
    return {"proposals": proposals}


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("gateway.main:app", host="0.0.0.0", port=GATEWAY_PORT, reload=True)
