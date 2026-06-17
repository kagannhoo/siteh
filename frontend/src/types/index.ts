export type Severity = "critical" | "high" | "medium" | "low";

export interface ThreatEvent {
  id: number;
  source_ip: string;
  target_country: string;
  target_country_code: string;
  source_country: string | null;
  source_country_code: string | null;
  latitude: number | null;
  longitude: number | null;
  attack_type: string;
  port: number | null;
  risk_score: number;
  severity?: Severity;
  data_source: string;
  abuse_confidence: number | null;
  created_at: string;
}

export interface MapPoint {
  country_code: string;
  country: string;
  lat: number;
  lng: number;
  attack_type: string;
  risk_score: number;
  source_ip: string;
  count: number;
}

export interface CountryStats {
  country_code: string;
  country_name: string;
  attack_count: number;
  avg_risk_score: number;
  top_attack_type?: string;
}

export interface DashboardStats {
  total_attacks_24h: number;
  unique_ips_24h: number;
  top_source_country: string | null;
  top_attack_type: string | null;
  avg_risk_score: number;
  attacks_by_type: Record<string, number>;
  attacks_by_country: CountryStats[];
}

export interface RiskAnalysis {
  overall_risk: number;
  trend: string;
  active_countries: CountryStats[];
  summary: string;
}

export interface SourceStatus {
  name: string;
  enabled: boolean;
  last_run: string | null;
  events_collected: number;
  message: string;
}

export interface Alert {
  id: number;
  severity: Severity;
  source_ip: string;
  source_country: string | null;
  attack_type: string;
  risk_score: number;
  data_source: string;
  created_at: string;
  message: string;
}

export interface TimelinePoint {
  hour: string;
  count: number;
  avg_risk: number;
}

export interface SocStatus {
  platform: string;
  mode: string;
  uptime: string;
  events_24h: number;
  critical_24h: number;
  events_last_hour: number;
  active_sources: number;
  total_sources: number;
  collector_interval_seconds: number;
  redis_connected: boolean;
  sources: SourceStatus[];
}

export interface CollectResult {
  collected: number;
  skipped: number;
  scanned: number;
  summary: string;
  by_source: Record<string, { new: number; skipped: number; message: string }>;
}

export interface LiveThreat {
  type: string;
  id?: number;
  source_ip: string;
  source_country?: string | null;
  attack_type: string;
  risk_score: number;
  severity: Severity;
  data_source: string;
  created_at?: string;
}
