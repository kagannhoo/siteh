import { Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { TimelinePoint } from "../../types";

interface Props {
  data: TimelinePoint[];
}

export default function TimelineChart({ data }: Props) {
  if (!data.length) return null;

  const chartData = data.map((d) => ({
    label: new Date(d.hour).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" }),
    count: d.count,
    risk: d.avg_risk,
  }));

  return (
    <section className="timeline-chart">
      <h2>24s Tehdit Akışı</h2>
      <ResponsiveContainer width="100%" height={120}>
        <LineChart data={chartData}>
          <XAxis dataKey="label" tick={{ fontSize: 10, fill: "#94a3b8" }} />
          <YAxis tick={{ fontSize: 10, fill: "#94a3b8" }} width={28} />
          <Tooltip
            contentStyle={{ background: "#1e293b", border: "1px solid #334155", fontSize: 12 }}
          />
          <Line type="monotone" dataKey="count" stroke="#3b82f6" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </section>
  );
}
