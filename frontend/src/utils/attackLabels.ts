const ATTACK_LABELS: Record<string, string> = {
  ssh_brute_force: "SSH Brute Force",
  ftp_brute_force: "FTP Brute Force",
  http_probe: "HTTP Sondası",
  port_scan: "Port Taraması",
  sql_injection: "SQL Enjeksiyon",
  ddos: "DDoS",
  malware: "Malware / SMB",
  exposed_redis: "Açık Redis",
  exposed_rdp: "Açık RDP",
  exposed_elasticsearch: "Açık Elasticsearch",
  exposed_database: "Açık Veritabanı",
  exposed_docker: "Açık Docker API",
  other: "Diğer",
};

export function formatAttack(type: string | null | undefined): string {
  if (!type) return "—";
  return ATTACK_LABELS[type] ?? type.replace(/_/g, " ");
}
