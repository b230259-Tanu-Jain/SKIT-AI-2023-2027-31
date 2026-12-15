const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Something went wrong");
  }

  return data;
}

// Get all companies
export function getCompanies() {
  return apiRequest("/companies/");
}

// Get details of a particular company
export function getCompanyDetails(companyName) {
  return apiRequest(
    `/companies/${encodeURIComponent(companyName)}`
  );
}

// Get personalised company recommendations
export function getCompanyRecommendations(profile) {
  return apiRequest("/recommendations/companies", {
    method: "POST",
    body: JSON.stringify(profile),
  });
}

// Get job-role recommendations
export function getJobRecommendations(profile) {
  return apiRequest("/recommendations/job-roles", {
    method: "POST",
    body: JSON.stringify(profile),
  });
}