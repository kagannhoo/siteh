import type { Alert } from "../../types";

interface Props {
  alerts: Alert[];
}

const SEV_COLOR: Record<string, string> = {
  critical: "#ef4444",
  high: "#f97316",
  medium: "#eab308",
  low: "#22c55e",
};

export default function AlertFeed({ alerts }: Props) {
  if (!alerts.length) return null;

  return (
    <section className="panel-section alert-feed">
      <h2>SOC Uyarıları</h2>
      <ul>
        {alerts.slice(0, 8).map((a) => (
          <li key={a.id} style={{ borderLeftColor: SEV_COLOR[a.severity] }}>
            <span className={`sev sev-${a.severity}`}>{a.severity}</span>
            <span className="alert-msg">{a.message}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
