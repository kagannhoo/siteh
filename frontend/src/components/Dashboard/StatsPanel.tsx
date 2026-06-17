import type { DashboardStats, LiveThreat, RiskAnalysis, SocStatus } from "../../types";
import AlertFeed from "./AlertFeed";
import SourceHealth from "./SourceHealth";

interface Props {
  stats: DashboardStats | null;
  risk: RiskAnalysis | null;
  soc: SocStatus | null;
  alerts: import("../../types").Alert[];
  liveFeed: LiveThreat[];
  scanResult: import("../../types").CollectResult | null;
  selectedCountryName: string | null;
  wsConnected: boolean;
  onRefresh: () => void;
  onCollect: () => void;
  loading: boolean;
}

function formatAttack(type: string | null): string {
  if (!type) return "—";
  return type.replace(/_/g, " ");
}

export default function StatsPanel({
  stats,
  risk,
  soc,
  alerts,
  liveFeed,
  scanResult,
  selectedCountryName,
  wsConnected,
  onRefresh,
  onCollect,
  loading,
}: Props) {
  return (
    <aside className="sidebar">
      <header className="sidebar-header">
        <h1>SİTEH</h1>
        <p className="subtitle">Global SOC · Siber İstihbarat Platformu</p>
        <div className="status-row">
          <span className={`status-dot ${wsConnected ? "live" : ""}`} />
          <span className="status-text">
            {wsConnected ? "7/24 Canlı İzleme" : "Bağlanıyor..."}
          </span>
          {soc && (
            <span className="uptime-badge">{soc.uptime}</span>
          )}
        </div>
      </header>

      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-value">{stats?.total_attacks_24h ?? soc?.events_24h ?? "—"}</span>
          <span className="stat-label">24s Global Olay</span>
        </div>
        <div className="stat-card critical-card">
          <span className="stat-value">{soc?.critical_24h ?? "—"}</span>
          <span className="stat-label">Kritik Uyarı</span>
        </div>
        <div className="stat-card accent">
          <span className="stat-value">{stats?.avg_risk_score ?? "—"}</span>
          <span className="stat-label">Risk Endeksi</span>
        </div>
        <div className="stat-card">
          <span className="stat-value">{soc?.active_sources ?? "—"}/{soc?.total_sources ?? 4}</span>
          <span className="stat-label">Aktif Kaynak</span>
        </div>
      </div>

      {scanResult && (
        <div className={`scan-feedback ${scanResult.collected > 0 ? "success" : "info"}`}>
          {scanResult.summary}
        </div>
      )}

      {selectedCountryName && (
        <div className="scan-feedback info">
          Harita filtresi: <strong>{selectedCountryName}</strong>
        </div>
      )}

      {liveFeed.length > 0 && (
        <section className="panel-section live-ticker">
          <h2>Canlı Akış</h2>
          <ul>
            {liveFeed.slice(0, 5).map((e, i) => (
              <li key={`${e.source_ip}-${i}`}>
                <span className={`sev sev-${e.severity}`}>{e.severity}</span>
                {e.source_ip} · {formatAttack(e.attack_type)}
              </li>
            ))}
          </ul>
        </section>
      )}

      <AlertFeed alerts={alerts} />

      {risk && (
        <section className="panel-section">
          <h2>Tehdit Analizi</h2>
          <div className="risk-badge" data-trend={risk.trend}>
            Risk: {risk.overall_risk}/100 — {risk.trend}
          </div>
          <p className="analysis-text">{risk.summary}</p>
        </section>
      )}

      {soc && <SourceHealth sources={soc.sources} redisConnected={soc.redis_connected} />}

      {stats && Object.keys(stats.attacks_by_type).length > 0 && (
        <section className="panel-section">
          <h2>Saldırı Vektörleri</h2>
          <ul className="type-list">
            {Object.entries(stats.attacks_by_type)
              .sort(([, a], [, b]) => b - a)
              .slice(0, 5)
              .map(([type, count]) => (
                <li key={type}>
                  <span>{formatAttack(type)}</span>
                  <span className="count">{count}</span>
                </li>
              ))}
          </ul>
        </section>
      )}

      <div className="actions">
        <button onClick={onRefresh} disabled={loading}>
          {loading ? "Yükleniyor..." : "Yenile"}
        </button>
        <button onClick={onCollect} disabled={loading} className="secondary">
          Tarama Başlat
        </button>
      </div>
    </aside>
  );
}
