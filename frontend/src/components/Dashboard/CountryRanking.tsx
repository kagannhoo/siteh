import type { CountryStats } from "../../types";

interface Props {
  countries: CountryStats[];
}

export default function CountryRanking({ countries }: Props) {
  if (!countries.length) return null;

  const max = countries[0]?.attack_count || 1;

  return (
    <section className="country-ranking">
      <h2>Kaynak Ülkeler</h2>
      <ul>
        {countries.slice(0, 8).map((c) => (
          <li key={c.country_code}>
            <div className="country-row">
              <span className="country-name">
                <span className="flag">{c.country_code}</span>
                {c.country_name}
              </span>
              <span className="country-count">{c.attack_count}</span>
            </div>
            <div className="bar-track">
              <div
                className="bar-fill"
                style={{ width: `${(c.attack_count / max) * 100}%` }}
              />
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
