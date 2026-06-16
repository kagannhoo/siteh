import type { DashboardStats, RiskAnalysis } from "../../types";

interface Props {
  stats: DashboardStats | null;
  risk: RiskAnalysis | null;
  wsConnected: boolean;
  onRefresh: () => void;
  onCollect: () => void;
  loading: boolean;
}

function formatAttack(type: string | null): string {
  if (!type) return "—";
  return type.replace(/_/g, " ");
}

export default function StatsPanel({ stats, risk, wsConnected, onRefresh, onCollect, loading }: Props) {
  return (
    <aside className="sidebar">
      <header className="sidebar-header">
        <h1>SİTEH</h1>
        <p className="subtitle">Siber İstihbarat Tehdit Haritası</p>
        <div className="status-row">
          <span className={`status-dot ${wsConnected ? "live" : ""}`} />
          <span className="status-text">{wsConnected ? "Canlı" : "Bağlanıyor..."}</span>
        </div>
      </header>

      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-value">{stats?.total_attacks_24h ?? "—"}</span>
          <span className="stat-label">Son 24s Saldırı</span>
        </div>
        <div className="stat-card">
          <span className="stat-value">{stats?.unique_ips_24h ?? "—"}</span>
          <span className="stat-label">Benzersiz IP</span>
        </div>
        <div className="stat-card accent">
          <span className="stat-value">{stats?.avg_risk_score ?? "—"}</span>
          <span className="stat-label">Ort. Risk Skoru</span>
        </div>
        <div className="stat-card">
          <span className="stat-value small">{formatAttack(stats?.top_attack_type ?? null)}</span>
          <span className="stat-label">Baskın Saldırı</span>
        </div>
      </div>

      {risk && (
        <section className="panel-section">
          <h2>AI Analiz</h2>
          <div className="risk-badge" data-trend={risk.trend}>
            Risk: {risk.overall_risk}/100 — {risk.trend}
          </div>
          <p className="analysis-text">{risk.summary}</p>
        </section>
      )}

      {stats && Object.keys(stats.attacks_by_type).length > 0 && (
        <section className="panel-section">
          <h2>Saldırı Türleri</h2>
          <ul className="type-list">
            {Object.entries(stats.attacks_by_type)
              .sort(([, a], [, b]) => b - a)
              .slice(0, 6)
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
          Veri Topla
        </button>
      </div>
    </aside>
  );
}
