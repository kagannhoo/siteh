import { useCallback, useEffect } from "react";
import TimelineChart from "./components/Charts/TimelineChart";
import CountryRanking from "./components/Dashboard/CountryRanking";
import StatsPanel from "./components/Dashboard/StatsPanel";
import ThreatMap from "./components/Map/ThreatMap";
import { triggerCollection } from "./hooks/useThreatData";
import { loadAllData, useWebSocket } from "./hooks/useWebSocket";
import { useThreatStore } from "./stores/threatStore";
import "./App.css";

export default function App() {
  const { mapPoints, stats, risk, soc, alerts, timeline, liveFeed, loading, wsConnected } =
    useThreatStore();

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
        soc={soc}
        alerts={alerts}
        liveFeed={liveFeed}
        wsConnected={wsConnected}
        onRefresh={refresh}
        onCollect={handleCollect}
        loading={loading}
      />
      <main className="map-container">
        <ThreatMap points={mapPoints} />
        <div className="map-overlay">
          <TimelineChart data={timeline} />
          {stats && <CountryRanking countries={stats.attacks_by_country} />}
        </div>
      </main>
    </div>
  );
}
