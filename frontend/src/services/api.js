const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function apiRequest(endpoint, options = {}) {
  const isFormData = options.body instanceof FormData;
  const headers = {
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    ...options.headers,
  };

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const responseText = await response.text();
  let data = null;
  try {
    data = responseText ? JSON.parse(responseText) : null;
  } catch {
    data = { detail: responseText || "Unexpected server response." };
  }

  if (!response.ok) {
    throw new Error(data?.detail || "The request could not be completed.");
  }
  return data;
}

export function normalizeCompany(company = {}) {
  return {
    ...company,
    name: company.name || company.firm || company.company_name || "Unknown company",
    score: company.company_intelligence_score ?? company.score ?? null,
    reviews: company.review_count ?? company.reviews ?? null,
    workLife: company.work_life_balance ?? company.workLife ?? null,
    culture: company.culture_values ?? company.culture ?? null,
    career: company.career_opp ?? company.career ?? null,
    compBenefits: company.comp_benefits ?? company.compBenefits ?? null,
  };
}

export function getCompanies() {
  return apiRequest("/companies/");
}

export function getCompanyDetails(companyName) {
  return apiRequest(`/companies/${encodeURIComponent(companyName)}`);
}

export function getCompanyRecommendations(profile) {
  return apiRequest("/recommendations/companies", {
    method: "POST",
    body: JSON.stringify(profile),
  });
}

export function getJobRecommendations(profile) {
  return apiRequest("/recommendations/job-roles", {
    method: "POST",
    body: JSON.stringify(profile),
  });
}

export function getResumeRoles() {
  return apiRequest("/resume/roles");
}

export function uploadResume(file, role = "", jobLimit = 5) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("job_limit", String(jobLimit));
  if (role) formData.append("role", role);
  return apiRequest("/resume/analyze", {
    method: "POST",
    body: formData,
  });
}
