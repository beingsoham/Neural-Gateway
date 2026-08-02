const SOURCE_LABELS = {
  "cache": { label: "Cache hit", color: "#10b981" },
  "backend": { label: "Live call", color: "#6b7280" },
  "prefetched": { label: "Predicted & prefetched", color: "#3b82f6" },
  "healed-retry": { label: "Healed (retry)", color: "#f59e0b" },
  "healed-fallback": { label: "Healed (fallback)", color: "#f59e0b" },
  "stale-cache": { label: "Healed (stale cache)", color: "#ef4444" },
};

export default function HealingFeed({ recentRequests }) {
  return (
    <div style={{ padding: 16, border: "1px solid #e5e7eb", borderRadius: 8 }}>
      <h3>Live request feed</h3>
      <div style={{ maxHeight: 300, overflowY: "auto" }}>
        {recentRequests.map((r, i) => {
          const meta = SOURCE_LABELS[r.source] || { label: r.source, color: "#6b7280" };
          return (
            <div
              key={i}
              style={{
                display: "flex",
                justifyContent: "space-between",
                padding: "6px 0",
                borderBottom: "1px solid #f3f4f6",
                fontSize: 14,
              }}
            >
              <span>{r.api_name}</span>
              <span style={{ color: meta.color, fontWeight: 500 }}>{meta.label}</span>
              <span style={{ color: "#9ca3af" }}>{Math.round(r.latency_ms)}ms</span>
            </div>
          );
        })}
        {recentRequests.length === 0 && <p style={{ color: "#9ca3af" }}>No requests yet.</p>}
      </div>
    </div>
  );
}
