import React, { useEffect, useMemo, useState } from "react";
import CompanyCard from "../components/CompanyCard";
import { getCompanies, normalizeCompany } from "../services/api";

function Companies() {
  const [companyData, setCompanyData] = useState([]);
  const [search, setSearch] = useState("");
  const [minScore, setMinScore] = useState("0");
  const [sortOrder, setSortOrder] = useState("high");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getCompanies()
      .then((rows) => {
        if (active) setCompanyData(Array.isArray(rows) ? rows.map(normalizeCompany) : []);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, []);

  const filteredCompanies = useMemo(() => {
    return companyData
      .filter((company) => company.name.toLowerCase().includes(search.trim().toLowerCase()))
      .filter((company) => {
        const score = Number(company.score);
        return Number.isFinite(score) && score >= Number(minScore);
      })
      .sort((a, b) => sortOrder === "high"
        ? Number(b.score) - Number(a.score)
        : Number(a.score) - Number(b.score));
  }, [companyData, search, minScore, sortOrder]);

  return (
    <div className="companies-page">
      <h1>Explore Companies</h1>
      <p className="page-subtitle">Compare workplace ratings and company insights.</p>

      <div className="company-filters">
        <input type="search" placeholder="Search companies..." aria-label="Search companies"
          value={search} onChange={(event) => setSearch(event.target.value)} />
        <select aria-label="Filter by minimum company score" value={minScore}
          onChange={(event) => setMinScore(event.target.value)}>
          <option value="0">All scores</option><option value="70">Score 70+</option>
          <option value="80">Score 80+</option><option value="90">Score 90+</option>
        </select>
        <select aria-label="Sort companies by score" value={sortOrder}
          onChange={(event) => setSortOrder(event.target.value)}>
          <option value="high">Highest score first</option><option value="low">Lowest score first</option>
        </select>
      </div>

      {loading && <p className="status-message">Loading companies...</p>}
      {error && <p className="error-message">{error}. Check that the API and MongoDB are running.</p>}
      {!loading && !error && <p className="results-count" aria-live="polite">
        {filteredCompanies.length} compan{filteredCompanies.length === 1 ? "y" : "ies"} found
      </p>}

      {!loading && !error && (filteredCompanies.length > 0 ? (
        <div className="companies-grid">
          {filteredCompanies.map((company) => <CompanyCard key={company.name} {...company} />)}
        </div>
      ) : (
        <div className="empty-results">
          No companies match your search or filters.
          <button type="button" className="secondary-btn" onClick={() => {
            setSearch(""); setMinScore("0"); setSortOrder("high");
          }}>Clear filters</button>
        </div>
      ))}
    </div>
  );
}

export default Companies;
