import React, { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import CompanyCard from "../components/CompanyCard";
import { getCompanies, normalizeCompany } from "../services/api";

function Dashboard() {
  const [companies, setCompanies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getCompanies()
      .then((rows) => {
        if (active) setCompanies(Array.isArray(rows) ? rows.map(normalizeCompany) : []);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, []);

  const topCompanies = useMemo(
    () => [...companies].sort((a, b) => Number(b.score || 0) - Number(a.score || 0)).slice(0, 3),
    [companies]
  );
  const totalReviews = companies.reduce((sum, company) => sum + (Number(company.reviews) || 0), 0);

  return (
    <div className="dashboard">
      <section className="dashboard-heading">
        <div>
          <h1>Welcome to WorkSphere</h1>
          <p>Discover companies that match your career goals.</p>
        </div>
        <Link to="/companies" className="primary-btn">Explore Companies</Link>
      </section>

      <section className="dashboard-stats" aria-label="Platform statistics">
        <article className="stat-card"><span>Companies Listed</span><h2>{companies.length}</h2></article>
        <article className="stat-card"><span>Employee Reviews</span><h2>{totalReviews.toLocaleString()}</h2></article>
        <article className="stat-card"><span>Job Postings</span><h2>1,167</h2></article>
      </section>

      <section className="dashboard-section">
        <div className="section-heading">
          <h2>Top Companies</h2>
          <Link to="/companies">View all</Link>
        </div>
        {loading && <p className="status-message">Loading company data...</p>}
        {error && <p className="error-message">{error}. Check that the API and MongoDB are running.</p>}
        {!loading && !error && topCompanies.length === 0 && <p>No company data is available yet.</p>}
        <div className="dashboard-company-list">
          {topCompanies.map((company) => <CompanyCard key={company.name} {...company} />)}
        </div>
      </section>
    </div>
  );
}

export default Dashboard;

