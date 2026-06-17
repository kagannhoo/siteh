import { useCallback, useEffect, useMemo } from "react";
import TimelineChart from "./components/Charts/TimelineChart";
import CountryRanking from "./components/Dashboard/CountryRanking";
import StatsPanel from "./components/Dashboard/StatsPanel";
import ThreatMap from "./components/Map/ThreatMap";
import { triggerCollection } from "./hooks/useThreatData";
import { loadAllData, useWebSocket } from "./hooks/useWebSocket";
import { useThreatStore } from "./stores/threatStore";
import "./App.css";

const COUNTRY_CENTERS: Record<string, [number, number]> = {
  CN: [35.86, 104.19], US: [37.09, -95.71], RU: [61.52, 105.32],
  DE: [51.16, 10.45], NL: [52.13, 5.29], TR: [38.96, 35.24],
  BR: [-14.23, -51.92], IN: [20.59, 78.96], GB: [55.37, -3.43],
  FR: [46.22, 2.21], KR: [35.9, 127.76], JP: [36.2, 138.25],
  UA: [48.37, 31.16], PL: [51.91, 19.14], RO: [45.94, 24.97],
};

export default function App() {
  const {
    mapPoints, stats, risk, soc, alerts, timeline, liveFeed,
    scanResult, selectedCountry, selectedCountryName, loading, wsConnected,
    setScanResult, setSelectedCountry,
  } = useThreatStore();

  const refresh = useCallback(() => {
    loadAllData();
  }, []);

  useWebSocket(refresh);

  useEffect(() => {
    refresh();
    const interval = setInterval(refresh, 60_000);
    return () => clearInterval(interval);
  }, [refresh, selectedCountry]);

  const handleCollect = async () => {
    try {
      const result = await triggerCollection();
      setScanResult(result);
      await loadAllData();
    } catch {
      setScanResult({
        collected: 0,
        skipped: 0,
        scanned: 0,
        summary: "Tarama başarısız — backend bağlantısını kontrol edin",
        by_source: {},
      });
    }
  };

  const handleSelectCountry = async (code: string, name: string) => {
    setSelectedCountry(code, name);
    await loadAllData(code);
  };

  const handleClearCountry = async () => {
    setSelectedCountry(null, null);
    await loadAllData(null);
  };

  const flyTarget = useMemo(() => {
    if (!selectedCountry) return null;
    const countryPoints = mapPoints.filter((p) => p.country_code === selectedCountry);
    if (countryPoints.length > 0) {
      const lat = countryPoints.reduce((s, p) => s + p.lat, 0) / countryPoints.length;
      const lng = countryPoints.reduce((s, p) => s + p.lng, 0) / countryPoints.length;
      return { lat, lng, zoom: 5 };
    }
    const center = COUNTRY_CENTERS[selectedCountry];
    if (center) return { lat: center[0], lng: center[1], zoom: 5 };
    return null;
  }, [selectedCountry, mapPoints]);

  return (
    <div className="app">
      <StatsPanel
        stats={stats}
        risk={risk}
        soc={soc}
        alerts={alerts}
        liveFeed={liveFeed}
        scanResult={scanResult}
        selectedCountryName={selectedCountryName}
        wsConnected={wsConnected}
        onRefresh={refresh}
        onCollect={handleCollect}
        loading={loading}
      />
      <main className="map-container">
        <ThreatMap points={mapPoints} flyTarget={flyTarget} />
        <div className="map-overlay">
          <TimelineChart data={timeline} />
          {stats && (
            <CountryRanking
              countries={stats.attacks_by_country}
              selectedCountry={selectedCountry}
              onSelectCountry={handleSelectCountry}
              onClearCountry={handleClearCountry}
            />
          )}
        </div>
      </main>
    </div>
  );
}
