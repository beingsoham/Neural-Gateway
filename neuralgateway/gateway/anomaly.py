"""
Flags unusual latency or error patterns using rolling statistics -
no trained model needed. Keeps the last N latency readings per API and
flags a new reading if it's a statistical outlier (z-score > 3).

Good enough for a demo dashboard: it's real math, it's explainable in
one sentence, and it doesn't need training data you don't have yet.
"""

import statistics
from collections import defaultdict

_WINDOW_SIZE = 100
_Z_SCORE_THRESHOLD = 3

_latency_history: dict[str, list[float]] = defaultdict(list)
_anomaly_log: list[dict] = []  # what the dashboard's HealingFeed/AnomalyAlert reads


def log_latency(api_name: str, latency_ms: float) -> bool:
    """
    Records a latency sample and returns True if it's flagged as anomalous.
    """
    history = _latency_history[api_name]

    flagged = False
    if len(history) >= 10:
        mean = statistics.mean(history)
        stdev = statistics.stdev(history) or 1e-6  # avoid divide-by-zero
        z_score = (latency_ms - mean) / stdev
        if abs(z_score) > _Z_SCORE_THRESHOLD:
            flagged = True
            _anomaly_log.append({
                "api": api_name,
                "latency_ms": latency_ms,
                "z_score": round(z_score, 2),
            })

    history.append(latency_ms)
    if len(history) > _WINDOW_SIZE:
        history.pop(0)

    return flagged


def get_recent_anomalies(limit: int = 20) -> list[dict]:
    return _anomaly_log[-limit:]


def get_stats_summary() -> dict:
    """Used by the /metrics endpoint for the dashboard."""
    return {
        api: {
            "count": len(history),
            "avg_latency_ms": round(statistics.mean(history), 1) if history else 0,
        }
        for api, history in _latency_history.items()
    }
