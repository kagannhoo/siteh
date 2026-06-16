import { useCallback, useEffect } from "react";
import CountryRanking from "./components/Dashboard/CountryRanking";
import StatsPanel from "./components/Dashboard/StatsPanel";
import ThreatMap from "./components/Map/ThreatMap";
import { triggerCollection } from "./hooks/useThreatData";
import { loadAllData, useWebSocket } from "./hooks/useWebSocket";
import { useThreatStore } from "./stores/threatStore";
import "./App.css";

export default function App() {
  const { mapPoints, stats, risk, loading, wsConnected } = useThreatStore();

  const refresh = useCallback(() => {
    loadAllData();
  }, []);

  useWebSocket(refresh);

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 60_000);
    return () => clearInterval(interval);
  }, [refresh]);

  const handleCollect = async () => {
    await triggerCollection();
    refresh();
  };

  return (
    <div className="app">
      <StatsPanel
        stats={stats}
        risk={risk}
        wsConnected={wsConnected}
        onRefresh={refresh}
        onCollect={handleCollect}
        loading={loading}
      />
      <main className="map-container">
        <ThreatMap points={mapPoints} />
        {stats && (
          <div className="map-overlay">
            <CountryRanking countries={stats.attacks_by_country} />
          </div>
        )}
      </main>
    </div>
  );
}
