import { create } from "zustand";
import type {
  Alert,
  DashboardStats,
  LiveThreat,
  MapPoint,
  RiskAnalysis,
  SocStatus,
  ThreatEvent,
  TimelinePoint,
} from "../types";

interface ThreatState {
  threats: ThreatEvent[];
  mapPoints: MapPoint[];
  stats: DashboardStats | null;
  risk: RiskAnalysis | null;
  soc: SocStatus | null;
  alerts: Alert[];
  timeline: TimelinePoint[];
  liveFeed: LiveThreat[];
  loading: boolean;
  wsConnected: boolean;
  setThreats: (threats: ThreatEvent[]) => void;
  setMapPoints: (points: MapPoint[]) => void;
  setStats: (stats: DashboardStats) => void;
  setRisk: (risk: RiskAnalysis) => void;
  setSoc: (soc: SocStatus) => void;
  setAlerts: (alerts: Alert[]) => void;
  setTimeline: (timeline: TimelinePoint[]) => void;
  pushLive: (event: LiveThreat) => void;
  setLoading: (loading: boolean) => void;
  setWsConnected: (connected: boolean) => void;
}

export const useThreatStore = create<ThreatState>((set) => ({
  threats: [],
  mapPoints: [],
  stats: null,
  risk: null,
  soc: null,
  alerts: [],
  timeline: [],
  liveFeed: [],
  loading: true,
  wsConnected: false,
  setThreats: (threats) => set({ threats }),
  setMapPoints: (mapPoints) => set({ mapPoints }),
  setStats: (stats) => set({ stats }),
  setRisk: (risk) => set({ risk }),
  setSoc: (soc) => set({ soc }),
  setAlerts: (alerts) => set({ alerts }),
  setTimeline: (timeline) => set({ timeline }),
  pushLive: (event) =>
    set((s) => ({ liveFeed: [event, ...s.liveFeed].slice(0, 30) })),
  setLoading: (loading) => set({ loading }),
  setWsConnected: (wsConnected) => set({ wsConnected }),
}));
