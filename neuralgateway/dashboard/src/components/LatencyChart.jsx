import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function LatencyChart({ recentRequests }) {
  // recentRequests comes in newest-first from the API - reverse for a left-to-right timeline
  const data = [...recentRequests].reverse().map((r, i) => ({
    index: i,
    latency: r.latency_ms,
  }));

  return (
    <div style={{ width: "100%", height: 260 }}>
      <h3>Latency over recent requests</h3>
      <ResponsiveContainer>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="index" label={{ value: "request #", position: "insideBottom", offset: -5 }} />
          <YAxis label={{ value: "ms", angle: -90, position: "insideLeft" }} />
          <Tooltip />
          <Line type="monotone" dataKey="latency" stroke="#6366f1" dot={false} strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
