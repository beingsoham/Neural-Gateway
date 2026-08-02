const GATEWAY_URL = "http://localhost:8000";

export async function fetchMetrics() {
  const response = await fetch(`${GATEWAY_URL}/metrics`);
  if (!response.ok) {
    throw new Error(`Metrics fetch failed: ${response.status}`);
  }
  return response.json();
}

export async function triggerCompositeDetection() {
  const response = await fetch(`${GATEWAY_URL}/admin/detect-composites`, {
    method: "POST",
  });
  return response.json();
}
