export default function CacheHitRate({ recentRequests, cacheSize }) {
  const total = recentRequests.length;
  const hits = recentRequests.filter((r) => r.source === "cache").length;
  const hitRate = total > 0 ? ((hits / total) * 100).toFixed(1) : "0.0";

  return (
    <div style={{ padding: 16, border: "1px solid #e5e7eb", borderRadius: 8 }}>
      <h3>Semantic cache</h3>
      <p style={{ fontSize: 32, margin: "8px 0", fontWeight: 600 }}>{hitRate}%</p>
      <p style={{ color: "#6b7280", margin: 0 }}>
        hit rate over last {total} requests &middot; {cacheSize} entries stored
      </p>
    </div>
  );
}
