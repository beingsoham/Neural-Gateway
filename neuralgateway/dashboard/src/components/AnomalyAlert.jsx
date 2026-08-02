export default function AnomalyAlert({ anomalies }) {
  if (!anomalies || anomalies.length === 0) {
    return (
      <div style={{ padding: 16, border: "1px solid #e5e7eb", borderRadius: 8, color: "#10b981" }}>
        No anomalies detected. All endpoints behaving normally.
      </div>
    );
  }

  return (
    <div style={{ padding: 16, border: "1px solid #fca5a5", borderRadius: 8, background: "#fef2f2" }}>
      <h3 style={{ color: "#b91c1c", marginTop: 0 }}>Anomalies detected</h3>
      {anomalies.map((a, i) => (
        <div key={i} style={{ fontSize: 14, marginBottom: 6 }}>
          <strong>{a.api}</strong> — latency {a.latency_ms}ms (z-score {a.z_score})
        </div>
      ))}
    </div>
  );
}
