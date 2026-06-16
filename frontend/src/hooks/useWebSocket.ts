import { useEffect, useRef } from "react";
import { useThreatStore } from "../stores/threatStore";
import { fetchDashboard, fetchMapData, fetchRisk, fetchThreats } from "./useThreatData";

const WS_URL = import.meta.env.VITE_WS_URL || `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}`;

export function useWebSocket(onRefresh: () => void) {
  const setWsConnected = useThreatStore((s) => s.setWsConnected);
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
          if (data.type === "new_threats") onRefresh();
        } catch {
          // ignore
        }
      };
    };

    connect();
    return () => {
      wsRef.current?.close();
    };
  }, [onRefresh, setWsConnected]);
}

export async function loadAllData() {
  const store = useThreatStore.getState();
  store.setLoading(true);
  try {
    const [threats, mapData, stats, risk] = await Promise.all([
      fetchThreats(),
      fetchMapData(),
      fetchDashboard(),
      fetchRisk(),
    ]);
    store.setThreats(threats);
    store.setMapPoints(mapData.points);
    store.setStats(stats);
    store.setRisk(risk);
  } finally {
    store.setLoading(false);
  }
}
