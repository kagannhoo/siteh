import type { CountryStats } from "../../types";

interface Props {
  countries: CountryStats[];
  selectedCountry: string | null;
  onSelectCountry: (code: string, name: string) => void;
  onClearCountry: () => void;
}

export default function CountryRanking({
  countries,
  selectedCountry,
  onSelectCountry,
  onClearCountry,
}: Props) {
  if (!countries.length) return null;

  const max = countries[0]?.attack_count || 1;

  return (
    <section className="country-ranking">
      <div className="country-ranking-header">
        <h2>Kaynak Ülkeler</h2>
        {selectedCountry && (
          <button type="button" className="clear-filter" onClick={onClearCountry}>
            Tümü
          </button>
        )}
      </div>
      {selectedCountry && (
        <p className="filter-active">Filtre: {selectedCountry}</p>
      )}
      <ul>
        {countries.slice(0, 8).map((c) => (
          <li key={c.country_code}>
            <button
              type="button"
              className={`country-btn ${selectedCountry === c.country_code ? "active" : ""}`}
              onClick={() => onSelectCountry(c.country_code, c.country_name)}
            >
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
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
