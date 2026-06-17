import { useEffect } from "react";
import { CircleMarker, MapContainer, Popup, TileLayer, useMap } from "react-leaflet";
import type { MapPoint } from "../../types";

interface Props {
  points: MapPoint[];
  flyTarget: { lat: number; lng: number; zoom: number } | null;
}

function riskColor(score: number): string {
  if (score >= 75) return "#ef4444";
  if (score >= 50) return "#f97316";
  if (score >= 25) return "#eab308";
  return "#22c55e";
}

function formatAttack(type: string): string {
  return type.replace(/_/g, " ");
}

function MapFlyTo({ target }: { target: { lat: number; lng: number; zoom: number } | null }) {
  const map = useMap();
  useEffect(() => {
    if (target) {
      map.flyTo([target.lat, target.lng], target.zoom, { duration: 1.2 });
    }
  }, [target, map]);
  return null;
}

export default function ThreatMap({ points, flyTarget }: Props) {
  return (
    <MapContainer
      center={[20, 0]}
      zoom={2}
      style={{ height: "100%", width: "100%", background: "#0f172a" }}
      minZoom={2}
      maxZoom={10}
    >
      <TileLayer
        attribution='&copy; <a href="https://carto.com/">CARTO</a>'
        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
      />
      <MapFlyTo target={flyTarget} />
      {points.map((p, i) => (
        <CircleMarker
          key={`${p.source_ip}-${i}`}
          center={[p.lat, p.lng]}
          radius={Math.min(4 + p.count * 2, 16)}
          pathOptions={{
            color: riskColor(p.risk_score),
            fillColor: riskColor(p.risk_score),
            fillOpacity: 0.7,
            weight: 1,
          }}
        >
          <Popup>
            <div style={{ fontSize: 13, lineHeight: 1.5 }}>
              <strong>{p.country || p.country_code}</strong>
              <br />
              IP: {p.source_ip}
              <br />
              Saldırı: {formatAttack(p.attack_type)}
              <br />
              Risk: {p.risk_score}/100
              <br />
              Sayı: {p.count}
            </div>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
