import { useEffect, useRef } from "react";
import { useThreatStore } from "../stores/threatStore";
import {
  fetchAlerts,
  fetchDashboard,
  fetchMapData,
  fetchRisk,
  fetchSocStatus,
  fetchThreats,
  fetchTimeline,
} from "./useThreatData";

const WS_URL =
  import.meta.env.VITE_WS_URL ||
  `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}`;

export function useWebSocket(onRefresh: () => void) {
  const setWsConnected = useThreatStore((s) => s.setWsConnected);
  const pushLive = useThreatStore((s) => s.pushLive);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const connect = () => {
      const ws = new WebSocket(`${WS_URL}/ws/threats`);
      wsRef.current = ws;

      ws.onopen = () => setWsConnected(true);
      ws.onclose = () => {
        setWsConnected(false);
        setTimeout(connect, 3000);
      };
      ws.onerror = () => ws.close();
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === "threat") {
            pushLive(data);
            onRefresh();
          } else if (data.type === "new_threats") {
            onRefresh();
          }
        } catch {
          // ignore
        }
      };
    };

    connect();
    return () => {
      wsRef.current?.close();
    };
  }, [onRefresh, pushLive, setWsConnected]);
}

export async function loadAllData(country?: string | null) {
  const store = useThreatStore.getState();
  const filter = country ?? store.selectedCountry;
  store.setLoading(true);
  try {
    const [threats, mapData, stats, risk, soc, alerts, timeline] = await Promise.all([
      fetchThreats(24, filter),
      fetchMapData(24, filter),
      fetchDashboard(),
      fetchRisk(),
      fetchSocStatus(),
      fetchAlerts(),
      fetchTimeline(),
    ]);
    store.setThreats(threats);
    store.setMapPoints(mapData.points);
    store.setStats(stats);
    store.setRisk(risk);
    store.setSoc(soc);
    store.setAlerts(alerts);
    store.setTimeline(timeline);
  } finally {
    store.setLoading(false);
  }
}
