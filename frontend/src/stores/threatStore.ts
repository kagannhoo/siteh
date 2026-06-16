import { create } from "zustand";
import type { DashboardStats, MapPoint, RiskAnalysis, ThreatEvent } from "../types";

interface ThreatState {
  threats: ThreatEvent[];
  mapPoints: MapPoint[];
  stats: DashboardStats | null;
  risk: RiskAnalysis | null;
  loading: boolean;
  wsConnected: boolean;
  setThreats: (threats: ThreatEvent[]) => void;
  setMapPoints: (points: MapPoint[]) => void;
  setStats: (stats: DashboardStats) => void;
  setRisk: (risk: RiskAnalysis) => void;
  setLoading: (loading: boolean) => void;
  setWsConnected: (connected: boolean) => void;
}

export const useThreatStore = create<ThreatState>((set) => ({
  threats: [],
  mapPoints: [],
  stats: null,
  risk: null,
  loading: true,
  wsConnected: false,
  setThreats: (threats) => set({ threats }),
  setMapPoints: (mapPoints) => set({ mapPoints }),
  setStats: (stats) => set({ stats }),
  setRisk: (risk) => set({ risk }),
  setLoading: (loading) => set({ loading }),
  setWsConnected: (wsConnected) => set({ wsConnected }),
}));
