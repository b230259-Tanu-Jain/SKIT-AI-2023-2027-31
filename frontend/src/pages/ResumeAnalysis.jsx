import React, { useEffect, useState } from "react";
import { getResumeRoles, uploadResume } from "../services/api";

function ListBlock({ title, items }) {
  if (!items || items.length === 0) return <div className="resume-result-block"><h3>{title}</h3><p>None detected.</p></div>;
  return <div className="resume-result-block"><h3>{title}</h3><ul>{items.map((item, index) => <li key={`${item}-${index}`}>{typeof item === "string" ? item : JSON.stringify(item)}</li>)}</ul></div>;
}

function displayPostingSkills(value) {
  if (Array.isArray(value)) return value.join(", ");
  if (typeof value !== "string" || !value.trim()) return "Not provided";
  return value.replace(/^\s*\[/, "").replace(/\]\s*$/, "").replaceAll("'", "");
}

export default function ResumeAnalysis({ mode = "resume" }) {
  const [file, setFile] = useState(null);
  const [roles, setRoles] = useState([]);
  const [role, setRole] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getResumeRoles()
      .then((data) => setRoles(Array.isArray(data.roles) ? data.roles : []))
      .catch((requestError) => setError(`Unable to load job roles: ${requestError.message}`));
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!file) { setError("Please select a PDF resume first."); return; }
    setLoading(true); setError(""); setResult(null);
    try {
      const data = await uploadResume(file, role, 5);
      setResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally { setLoading(false); }
  }

  const profile = result?.profile;
  const gap = result?.skill_gap;
  const readiness = result?.career_readiness;
  const isSkillGap = mode === "skill-gap";

  return (
    <div className="resume-page">
      <h1 className="page-title">{isSkillGap ? "Skill Gap & Career Readiness" : "Resume Analysis"}</h1>
      <p className="page-subtitle">Upload a text-based PDF resume to extract profile information, find relevant job postings, and compare your skills with a selected role.</p>

      <form className="section resume-upload-form" onSubmit={handleSubmit}>
        <label htmlFor="resume-file">Upload resume (PDF, maximum 10 MB)</label>
        <input id="resume-file" type="file" accept="application/pdf,.pdf"
          onChange={(event) => setFile(event.target.files?.[0] || null)} />
        <label htmlFor="target-role">Target job role (optional)</label>
        <select id="target-role" value={role} onChange={(event) => setRole(event.target.value)}>
          <option value="">Select a role for skill-gap analysis</option>
          {roles.map((item) => <option key={item} value={item}>{item}</option>)}
        </select>
        <button type="submit" disabled={loading}>{loading ? "Analyzing resume..." : "Analyze Resume"}</button>
        <p className="helper-text">The uploaded file is processed temporarily and is not saved by this API.</p>
      </form>

      {error && <p className="error-message">{error}</p>}
      {loading && <p className="status-message">Extracting resume details and matching skills...</p>}

      {profile && (
        <>
          <section className="section">
            <h2>Extracted Resume Profile</h2>
            <div className="resume-profile-grid">
              <p><strong>Name:</strong> {profile.name || "Not detected"}</p>
              <p><strong>Email:</strong> {profile.email || "Not detected"}</p>
              <p><strong>Phone:</strong> {profile.phone || "Not detected"}</p>
            </div>
            <ListBlock title="Detected Skills" items={profile.skills} />
            <ListBlock title="Education" items={profile.education} />
            <ListBlock title="Experience" items={profile.experience} />
            <ListBlock title="Projects" items={profile.projects} />
            <ListBlock title="Certifications" items={profile.certifications} />
          </section>

          <section className="section">
            <h2>Job Posting Matches</h2>
            {result.job_matching_note && <p className="helper-text">{result.job_matching_note}</p>}
            {result.predicted_job_category && <p>Predicted broad category: <strong>{result.predicted_job_category}</strong></p>}
            {result.job_matches?.length ? <div className="company-grid">
              {result.job_matches.map((job, index) => (
                <article className="company-card" key={job.job_id || index}>
                  <span>Match #{index + 1} · {job.category}</span>
                  <h3>{job.job_title}</h3>
                  <p>Text similarity: <strong>{job.match_score}/100</strong></p>
                  <p>Skills: {displayPostingSkills(job.job_skill_set)}</p>
                </article>
              ))}
            </div> : <p>No job posting matches are available.</p>}
          </section>

          {role && result.selected_role && (
            <>
              <section className="section">
                <h2>Skill Gap Analysis: {result.selected_role}</h2>
                <p>Required-skill coverage: <strong>{gap?.required_skills?.coverage_percent ?? 0}%</strong></p>
                <ListBlock title="Matched Required Skills" items={gap?.required_skills?.matched} />
                <ListBlock title="Missing Required Skills" items={gap?.required_skills?.missing} />
                <ListBlock title="Matched Preferred Skills" items={gap?.preferred_skills?.matched} />
                <ListBlock title="Missing Preferred Skills" items={gap?.preferred_skills?.missing} />
                <p className="helper-text">{gap?.note}</p>
              </section>
              <section className="section">
                <h2>Career Readiness</h2>
                <div className="readiness-score">{readiness?.readiness_score ?? 0}<span>/100</span></div>
                <p>{readiness?.formula}</p>
                <ListBlock title="Suggested Next Steps" items={readiness?.next_steps} />
                <p className="helper-text">{readiness?.limitation}</p>
              </section>
            </>
          )}
        </>
      )}
    </div>
  );
}
