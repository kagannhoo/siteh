import type { SourceStatus } from "../../types";

interface Props {
  sources: SourceStatus[];
  redisConnected?: boolean;
}

export default function SourceHealth({ sources, redisConnected }: Props) {
  return (
    <section className="panel-section source-health">
      <h2>Kaynak Durumu</h2>
      <ul>
        {sources.map((s) => (
          <li key={s.name}>
            <span className={`src-dot ${s.enabled ? "on" : "off"}`} />
            <span className="src-name">{s.name}</span>
            <span className="src-msg">{s.message}</span>
          </li>
        ))}
        <li>
          <span className={`src-dot ${redisConnected ? "on" : "off"}`} />
          <span className="src-name">redis</span>
          <span className="src-msg">{redisConnected ? "Pub/Sub aktif" : "Bağlantı yok"}</span>
        </li>
      </ul>
    </section>
  );
}
