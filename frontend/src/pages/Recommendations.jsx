import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "../App.css";

const sampleCompanies = [
  {
    name: "Microsoft",
    score: 92,
    workLife: 88,
    culture: 90,
    career: 91,
    compBenefits: 89,
    reviews: 1250,
    reason: "Strong overall company intelligence score."
  },
  {
    name: "Google",
    score: 90,
    workLife: 85,
    culture: 92,
    career: 94,
    compBenefits: 91,
    reviews: 1100,
    reason: "Strong culture and career opportunity ratings."
  },
  {
    name: "Adobe",
    score: 87,
    workLife: 89,
    culture: 88,
    career: 85,
    compBenefits: 86,
    reviews: 850,
    reason: "Good work-life balance and workplace ratings."
  }
];

// Converts company ratings to a 0-100 scale.
// Supports both 1-5 and 0-100 rating formats.
function ratingTo100(value) {
  if (value === null || value === undefined || value === "") {
    return null;
  }

  const number = Number(value);

  if (!Number.isFinite(number) || number < 0) {
    return null;
  }

  return Math.min(number <= 5 ? number * 20 : number, 100);
}

// Calculates preference score using all available attributes.
function calculatePreferenceScore(company, preferences) {
  const preferenceFields = [
    ["workLife", preferences.workLife],
    ["culture", preferences.culture],
    ["career", preferences.career],
    ["compBenefits", preferences.compBenefits]
  ];

  const scores = [];

  preferenceFields.forEach(([key, desired]) => {
    const actual = ratingTo100(company[key]);

    if (Number.isFinite(desired) && actual !== null) {
      const normalizedDesired = Math.max(0, Math.min(100, desired));

      scores.push(100 - Math.abs(actual - normalizedDesired));
    }
  });

  // Same fallback as Tanu's Python module.
  if (scores.length === 0) {
    return 50;
  }

  return Number(
    (scores.reduce((total, score) => total + score, 0) / scores.length)
      .toFixed(2)
  );
}

export default function Recommendations() {
  const navigate = useNavigate();

  const [skills, setSkills] = useState("Python, Java, SQL");

  const [workLife, setWorkLife] = useState(80);
  const [culture, setCulture] = useState(80);
  const [career, setCareer] = useState(80);
  const [compBenefits, setCompBenefits] = useState(80);

  const [results, setResults] = useState([]);

  function generateRecommendations(event) {
    event.preventDefault();

    const preferences = {
      workLife: Number(workLife),
      culture: Number(culture),
      career: Number(career),
      compBenefits: Number(compBenefits)
    };

    const ranked = sampleCompanies
      .map((company) => {
        const companyScore = Number(company.score);

        if (
          !Number.isFinite(companyScore) ||
          companyScore < 0
        ) {
          return null;
        }

        const intelligenceScore = Math.min(companyScore, 100);

        const preferenceScore = calculatePreferenceScore(
          company,
          preferences
        );

        // Same 70:30 formula as Tanu's Python module.
        const recommendationScore = Number(
          (
            intelligenceScore * 0.70 +
            preferenceScore * 0.30
          ).toFixed(2)
        );

        return {
          ...company,
          score: intelligenceScore,
          preferenceScore,
          recommendationScore
        };
      })
      .filter(Boolean);

    // Sort by recommendation score, then review count.
    ranked.sort((a, b) => {
      const scoreDifference =
        b.recommendationScore - a.recommendationScore;

      if (scoreDifference !== 0) {
        return scoreDifference;
      }

      return b.reviews - a.reviews;
    });

    setResults(ranked);
  }

  return (
    <div className="recommendations-page">
      <h1 className="page-title">
        Personalized Recommendations
      </h1>

      <p className="page-subtitle">
        Explore companies based on your workplace preferences and skills.
      </p>

      <form
        className="section"
        onSubmit={generateRecommendations}
      >
        <h2>Your Career Preferences</h2>

        <label htmlFor="skills">Your skills</label>

        <input
          id="skills"
          className="search-box"
          value={skills}
          onChange={(event) => setSkills(event.target.value)}
          placeholder="Python, Java, SQL"
        />

        <p className="page-subtitle">
          Skills will be used for job-role recommendations.
          They do not affect company rankings.
        </p>

        <label htmlFor="workLife">
          Desired work-life balance: {workLife}
        </label>

        <input
          id="workLife"
          type="range"
          min="0"
          max="100"
          value={workLife}
          onChange={(event) =>
            setWorkLife(Number(event.target.value))
          }
        />

        <label htmlFor="culture">
          Desired culture and values: {culture}
        </label>

        <input
          id="culture"
          type="range"
          min="0"
          max="100"
          value={culture}
          onChange={(event) =>
            setCulture(Number(event.target.value))
          }
        />

        <label htmlFor="career">
          Desired career opportunities: {career}
        </label>

        <input
          id="career"
          type="range"
          min="0"
          max="100"
          value={career}
          onChange={(event) =>
            setCareer(Number(event.target.value))
          }
        />

        <label htmlFor="compBenefits">
          Desired compensation and benefits: {compBenefits}
        </label>

        <input
          id="compBenefits"
          type="range"
          min="0"
          max="100"
          value={compBenefits}
          onChange={(event) =>
            setCompBenefits(Number(event.target.value))
          }
        />

        <button type="submit">
          Generate Recommendations
        </button>
      </form>

      <section className="recommendation-results">
        <h2>Recommended Companies</h2>

        {results.length === 0 ? (
          <p>
            Set your preferences and click Generate Recommendations.
          </p>
        ) : (
          <div className="company-grid">
            {results.map((company, index) => (
              <article
                className="company-card"
                key={company.name}
              >
                <span>Rank #{index + 1}</span>

                <h3>{company.name}</h3>

                <p>
                  Company Intelligence:{" "}
                  <strong>{company.score}/100</strong>
                </p>

                <p>
                  Preference Match:{" "}
                  <strong>{company.preferenceScore}/100</strong>
                </p>

                <p>
                  Final Recommendation:{" "}
                  <strong>
                    {company.recommendationScore}/100
                  </strong>
                </p>

                <p>{company.reason}</p>

                <button
                  type="button"
                  onClick={() =>
                    navigate("/company-details", {
                      state: { company }
                    })
                  }
                >
                  View Details
                </button>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "../App.css";

import {
  getCompanyRecommendations,
  getJobRecommendations,
} from "../services/api";

export default function Recommendations() {
  const navigate = useNavigate();

  const [skills, setSkills] = useState("Python, Java, SQL");

  const [workLife, setWorkLife] = useState(80);
  const [culture, setCulture] = useState(80);
  const [career, setCareer] = useState(80);
  const [compBenefits, setCompBenefits] = useState(80);

  const [results, setResults] = useState([]);
  const [jobResults, setJobResults] = useState([]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [showJobs, setShowJobs] = useState(false);

  function getProfile() {
    return {
      skills,
      work_life_balance: Number(workLife),
      culture_values: Number(culture),
      career_opp: Number(career),
      comp_benefits: Number(compBenefits),
      top_n: 5,
    };
  }

  async function generateCompanyRecommendations(event) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResults([]);
    setJobResults([]);
    setShowJobs(false);

    try {
      const data = await getCompanyRecommendations(getProfile());

      const recommendations = Array.isArray(data.recommendations)
        ? data.recommendations
        : typeof data.recommendations === "string"
          ? JSON.parse(data.recommendations)
          : [];

      setResults(
        recommendations.map((company) => ({
          ...company,
          name:
            company.name ||
            company.firm ||
            company.company_name,
          score:
            company.company_intelligence_score ??
            company.score,
        }))
      );
    } catch (err) {
      setError(err.message || "Unable to generate recommendations.");
    } finally {
      setLoading(false);
    }
  }

  async function generateJobRecommendations() {
    setLoading(true);
    setError("");
    setJobResults([]);
    setShowJobs(true);

    try {
      const data = await getJobRecommendations(getProfile());

      const recommendations = Array.isArray(data.recommendations)
        ? data.recommendations
        : typeof data.recommendations === "string"
          ? JSON.parse(data.recommendations)
          : [];

      setJobResults(recommendations);
    } catch (err) {
      setError(err.message || "Unable to generate job recommendations.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="recommendations-page">
      <h1 className="page-title">
        Personalized Recommendations
      </h1>

      <p className="page-subtitle">
        Discover companies and job roles matching your career preferences.
      </p>

      <form
        className="section"
        onSubmit={generateCompanyRecommendations}
      >
        <h2>Your Career Preferences</h2>

        <label htmlFor="skills">Your skills</label>

        <input
          id="skills"
          className="search-box"
          value={skills}
          onChange={(event) => setSkills(event.target.value)}
          placeholder="Python, Java, SQL"
        />

        <label htmlFor="workLife">
          Desired work-life balance: {workLife}
        </label>

        <input
          id="workLife"
          type="range"
          min="0"
          max="100"
          value={workLife}
          onChange={(event) => setWorkLife(Number(event.target.value))}
        />

        <label htmlFor="culture">
          Desired culture and values: {culture}
        </label>

        <input
          id="culture"
          type="range"
          min="0"
          max="100"
          value={culture}
          onChange={(event) => setCulture(Number(event.target.value))}
        />

        <label htmlFor="career">
          Desired career opportunities: {career}
        </label>

        <input
          id="career"
          type="range"
          min="0"
          max="100"
          value={career}
          onChange={(event) => setCareer(Number(event.target.value))}
        />

        <label htmlFor="compBenefits">
          Desired compensation and benefits: {compBenefits}
        </label>

        <input
          id="compBenefits"
          type="range"
          min="0"
          max="100"
          value={compBenefits}
          onChange={(event) =>
            setCompBenefits(Number(event.target.value))
          }
        />

        <button type="submit" disabled={loading}>
          {loading ? "Please wait..." : "Generate Company Recommendations"}
        </button>

        <button
          type="button"
          disabled={loading}
          onClick={generateJobRecommendations}
        >
          Generate Job Recommendations
        </button>
      </form>

      {error && (
        <p className="error-message">
          {error}
        </p>
      )}

      {!showJobs && (
        <section className="recommendation-results">
          <h2>Recommended Companies</h2>

          {results.length === 0 ? (
            <p>
              Set your preferences and generate company recommendations.
            </p>
          ) : (
            <div className="company-grid">
              {results.map((company, index) => (
                <article
                  className="company-card"
                  key={company.name || index}
                >
                  <span>Rank #{index + 1}</span>

                  <h3>{company.name}</h3>

                  <p>
                    Company Intelligence:{" "}
                    <strong>
                      {company.score ?? "N/A"}/100
                    </strong>
                  </p>

                  <p>
                    Preference Match:{" "}
                    <strong>
                      {company.preference_score ?? "N/A"}/100
                    </strong>
                  </p>

                  <p>
                    Final Recommendation:{" "}
                    <strong>
                      {company.recommendation_score ?? "N/A"}/100
                    </strong>
                  </p>

                  <p>
                    Reviews: {company.review_count ?? "N/A"}
                  </p>

                  <button
                    type="button"
                    onClick={() =>
                      navigate("/company-details", {
                        state: { company },
                      })
                    }
                  >
                    View Details
                  </button>
                </article>
              ))}
            </div>
          )}
        </section>
      )}

      {showJobs && (
        <section className="recommendation-results">
          <h2>Recommended Job Roles</h2>

          {jobResults.length === 0 ? (
            <p>No job-role recommendations are available.</p>
          ) : (
            <div className="company-grid">
              {jobResults.map((job, index) => (
                <article
                  className="company-card"
                  key={job.job_role || index}
                >
                  <span>Rank #{index + 1}</span>

                  <h3>{job.job_role}</h3>

                  <p>
                    Suitability Score:{" "}
                    <strong>
                      {job.role_suitability_score}/100
                    </strong>
                  </p>

                  <p>
                    Matched Skills:{" "}
                    {(job.matched_skills || []).join(", ") || "None"}
                  </p>

                  <p>
                    Missing Skills:{" "}
                    {(job.missing_skills || []).join(", ") || "None"}
                  </p>
                </article>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}