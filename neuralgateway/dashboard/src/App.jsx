import { useEffect, useState } from "react";
import { fetchMetrics, triggerCompositeDetection } from "./api";
import LatencyChart from "./components/LatencyChart";
import CacheHitRate from "./components/CacheHitRate";
import HealingFeed from "./components/HealingFeed";
import AnomalyAlert from "./components/AnomalyAlert";

const POLL_INTERVAL_MS = 2000;

export default function App() {
  const [metrics, setMetrics] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function poll() {
      try {
        const data = await fetchMetrics();
        if (!cancelled) {
          setMetrics(data);
          setError(null);
        }
      } catch (e) {
        if (!cancelled) setError(e.message);
      }
    }

    poll();
    const interval = setInterval(poll, POLL_INTERVAL_MS);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, []);

  if (error) {
    return (
      <div style={{ padding: 32, fontFamily: "sans-serif" }}>
        <h2>Can't reach the gateway</h2>
        <p>Make sure it's running: <code>uvicorn gateway.main:app --port 8000</code></p>
        <p style={{ color: "#ef4444" }}>{error}</p>
      </div>
    );
  }

  if (!metrics) {
    return <div style={{ padding: 32, fontFamily: "sans-serif" }}>Loading metrics…</div>;
  }

  return (
    <div style={{ padding: 32, fontFamily: "sans-serif", maxWidth: 1000, margin: "0 auto" }}>
      <h1>NeuralGateway</h1>
      <p style={{ color: "#6b7280" }}>Self-learning API gateway — live dashboard</p>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 24 }}>
        <CacheHitRate recentRequests={metrics.recent_requests} cacheSize={metrics.cache_size} />
        <AnomalyAlert anomalies={metrics.recent_anomalies} />
      </div>

      <div style={{ marginBottom: 24, border: "1px solid #e5e7eb", borderRadius: 8, padding: 16 }}>
        <LatencyChart recentRequests={metrics.recent_requests} />
      </div>

      <div style={{ marginBottom: 24 }}>
        <HealingFeed recentRequests={metrics.recent_requests} />
      </div>

      <div style={{ padding: 16, border: "1px solid #e5e7eb", borderRadius: 8 }}>
        <h3>Composite endpoint discovery</h3>
        <button onClick={() => triggerCompositeDetection().then(() => fetchMetrics().then(setMetrics))}>
          Run detection now
        </button>
        {metrics.discovered_composites.length === 0 ? (
          <p style={{ color: "#9ca3af" }}>None discovered yet — run detection after some traffic.</p>
        ) : (
          metrics.discovered_composites.map((c, i) => (
            <div key={i} style={{ marginTop: 8, fontSize: 14 }}>
              <strong>{c.composite_name}</strong>: {c.calls_combined?.join(" → ")} ({c.occurrences} occurrences)
              <br />
              <span style={{ color: "#6b7280" }}>{c.reasoning}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
