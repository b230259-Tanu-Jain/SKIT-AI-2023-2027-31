import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  getCompanyRecommendations,
  getJobRecommendations,
  normalizeCompany,
} from "../services/api";

export default function Recommendations() {
  const navigate = useNavigate();
  const [skills, setSkills] = useState("Python, Java, SQL");
  const [workLife, setWorkLife] = useState(80);
  const [culture, setCulture] = useState(80);
  const [career, setCareer] = useState(80);
  const [compBenefits, setCompBenefits] = useState(80);
  const [companyResults, setCompanyResults] = useState([]);
  const [jobResults, setJobResults] = useState([]);
  const [activeResult, setActiveResult] = useState("companies");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function getProfile() {
    return {
      skills: skills.split(",").map((skill) => skill.trim()).filter(Boolean),
      work_life_balance: Number(workLife),
      culture_values: Number(culture),
      career_opp: Number(career),
      comp_benefits: Number(compBenefits),
      top_n: 5,
    };
  }

  async function generateCompanies(event) {
    event.preventDefault();
    setLoading(true); setError(""); setActiveResult("companies");
    try {
      const data = await getCompanyRecommendations(getProfile());
      const rows = Array.isArray(data) ? data : data?.recommendations || [];
      setCompanyResults(rows.map((company) => ({
        ...normalizeCompany(company),
        preferenceScore: company.preference_score,
        recommendationScore: company.recommendation_score,
      })));
    } catch (requestError) {
      setError(requestError.message);
      setCompanyResults([]);
    } finally { setLoading(false); }
  }

  async function generateJobs() {
    setLoading(true); setError(""); setActiveResult("jobs");
    try {
      const data = await getJobRecommendations(getProfile());
      setJobResults(Array.isArray(data) ? data : data?.recommendations || []);
    } catch (requestError) {
      setError(requestError.message);
      setJobResults([]);
    } finally { setLoading(false); }
  }

  return (
    <div className="recommendations-page">
      <h1 className="page-title">Personalized Recommendations</h1>
      <p className="page-subtitle">Find companies and job postings that match your preferences and skills.</p>

      <form className="section recommendation-form" onSubmit={generateCompanies}>
        <h2>Your Career Preferences</h2>
        <label htmlFor="skills">Your skills (comma-separated)</label>
        <input id="skills" className="search-box" value={skills}
          onChange={(event) => setSkills(event.target.value)} placeholder="Python, Java, SQL" />
        <p className="helper-text">Skills are used for job-posting recommendations, not company rankings.</p>

        <div className="preference-control">
          <label htmlFor="workLife">Desired work-life balance: {workLife}</label>
          <input id="workLife" type="range" min="0" max="100" value={workLife}
            onChange={(event) => setWorkLife(Number(event.target.value))} />
        </div>
        <div className="preference-control">
          <label htmlFor="culture">Desired culture and values: {culture}</label>
          <input id="culture" type="range" min="0" max="100" value={culture}
            onChange={(event) => setCulture(Number(event.target.value))} />
        </div>
        <div className="preference-control">
          <label htmlFor="career">Desired career opportunities: {career}</label>
          <input id="career" type="range" min="0" max="100" value={career}
            onChange={(event) => setCareer(Number(event.target.value))} />
        </div>
        <div className="preference-control">
          <label htmlFor="compBenefits">Desired compensation and benefits: {compBenefits}</label>
          <input id="compBenefits" type="range" min="0" max="100" value={compBenefits}
            onChange={(event) => setCompBenefits(Number(event.target.value))} />
        </div>

        <div className="button-row">
          <button type="submit" disabled={loading}>{loading && activeResult === "companies" ? "Loading..." : "Generate Company Recommendations"}</button>
          <button type="button" className="secondary-btn" disabled={loading} onClick={generateJobs}>
            {loading && activeResult === "jobs" ? "Loading..." : "Find Matching Job Postings"}
          </button>
        </div>
      </form>

      {error && <p className="error-message">{error}</p>}
      {loading && <p className="status-message">Generating recommendations...</p>}

      {activeResult === "companies" && companyResults.length > 0 && (
        <section className="recommendation-results">
          <h2>Recommended Companies</h2>
          <div className="company-grid">
            {companyResults.map((company, index) => (
              <article className="company-card recommendation-card" key={company.name || index}>
                <span>Rank #{index + 1}</span>
                <h3>{company.name}</h3>
                <p>Employee reviews: {company.reviews ?? "N/A"}</p>
                <div className="recommendation-scores">
                  <p>Company intelligence: <strong>{company.score ?? "N/A"}/100</strong></p>
                  <p>Preference match: <strong>{company.preferenceScore ?? "N/A"}/100</strong></p>
                  <p>Final recommendation: <strong>{company.recommendationScore ?? "N/A"}/100</strong></p>
                </div>
                <button type="button" onClick={() => navigate("/company-details", { state: { company } })}>View Details</button>
              </article>
            ))}
          </div>
        </section>
      )}

      {activeResult === "jobs" && (
        <section className="recommendation-results">
          <h2>Matching Job Postings</h2>
          {jobResults.length === 0 && !loading ? <p>No matching postings found. Enter skills and try again.</p> : (
            <div className="company-grid">
              {jobResults.map((job, index) => (
                <article className="company-card" key={job.job_id || `${job.job_title}-${index}`}>
                  <span>Rank #{index + 1} · {job.category || "Job posting"}</span>
                  <h3>{job.job_title || job.job_role}</h3>
                  <p>Suitability score: <strong>{job.role_suitability_score}/100</strong></p>
                  <p>Exact skill match: <strong>{job.skill_match_score}/100</strong></p>
                  <p>Semantic similarity: <strong>{job.similarity_score}/100</strong></p>
                  <p><strong>Matched skills:</strong> {(job.matched_skills || []).join(", ") || "None detected"}</p>
                  <p><strong>Missing skills:</strong> {(job.missing_skills || []).join(", ") || "None"}</p>
                  {job.job_description && <details><summary>View job description</summary><p>{job.job_description}</p></details>}
                </article>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
