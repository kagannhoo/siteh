const API_BASE = import.meta.env.VITE_API_URL || "";

async function fetchJson<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export async function fetchThreats(hours = 24) {
  return fetchJson<import("../types").ThreatEvent[]>(`/api/threats?hours=${hours}`);
}

export async function fetchMapData(hours = 24) {
  return fetchJson<{ points: import("../types").MapPoint[]; total: number }>(
    `/api/threats/map?hours=${hours}`
  );
}

export async function fetchDashboard(hours = 24) {
  return fetchJson<import("../types").DashboardStats>(`/api/analysis/dashboard?hours=${hours}`);
}

export async function fetchRisk() {
  return fetchJson<import("../types").RiskAnalysis>("/api/analysis/risk");
}

export async function fetchSources() {
  return fetchJson<import("../types").SourceStatus[]>("/api/sources/status");
}

export async function triggerCollection() {
  const res = await fetch(`${API_BASE}/api/sources/collect`, { method: "POST" });
  if (!res.ok) throw new Error(`Collection failed: ${res.status}`);
  return res.json();
}
