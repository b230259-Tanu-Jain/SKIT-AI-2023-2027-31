"""Local API integration for Vanshika's resume and role-analysis modules.

Uploaded PDFs are processed in a temporary file and are not retained. This is
an integration baseline for local development, not a production deployment:
authentication, persistent user profiles, and OCR are outside this module.
"""

from __future__ import annotations

import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from features.career_readiness.main import score_career_readiness
from features.resume_analysis.job_matcher import JobMatcher, load_model
from features.resume_analysis.resume_parser import parse_resume
from features.skill_gap.job_roles import find_job_role, load_job_role_skills
from features.skill_gap.main import analyze_skill_gap


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROLE_DATA_PATH = PROJECT_ROOT / "data/raw/job_role_skills.csv"
MATCHER_PATH = PROJECT_ROOT / "features/resume_analysis/models/job_postings_matcher.joblib"
MAX_RESUME_BYTES = 10 * 1024 * 1024

app = FastAPI(
    title="WorkSphere Resume Intelligence API",
    version="0.1.0",
    description="Local development API for resume extraction, role matching, skill gaps, and readiness scoring.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@lru_cache(maxsize=1)
def _roles():
    return load_job_role_skills(ROLE_DATA_PATH)


@lru_cache(maxsize=1)
def _matcher() -> JobMatcher:
    return load_model(MATCHER_PATH)


def _profile_from_upload(upload: UploadFile) -> dict[str, Any]:
    filename = upload.filename or ""
    if Path(filename).suffix.casefold() != ".pdf":
        raise HTTPException(status_code=415, detail="Upload a PDF resume.")

    try:
        upload.file.seek(0)
        contents = upload.file.read(MAX_RESUME_BYTES + 1)
    except Exception as error:
        raise HTTPException(status_code=400, detail="Could not read the uploaded resume.") from error

    if len(contents) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume PDF must be 10 MB or smaller.")
    if not contents:
        raise HTTPException(status_code=400, detail="Resume PDF is empty.")

    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf") as temporary_file:
            temporary_file.write(contents)
            temporary_file.flush()
            return parse_resume(temporary_file.name)
    except (ValueError, RuntimeError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


def _profile_summary(profile: dict[str, Any]) -> dict[str, Any]:
    """Return extracted fields without echoing the full resume text."""
    fields = ("name", "email", "phone", "skills", "education", "experience", "projects", "certifications")
    return {field: profile.get(field) for field in fields}


def _select_role(role_name: str):
    try:
        return find_job_role(_roles(), role_name)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "worksphere-resume-intelligence"}


@app.post("/api/resume/analyze")
def resume_analysis(resume: UploadFile = File(...)) -> dict[str, Any]:
    profile = _profile_from_upload(resume)
    return {"profile": _profile_summary(profile)}


@app.post("/api/resume/recommend")
def resume_recommendations(resume: UploadFile = File(...), limit: int = Form(5)) -> dict[str, Any]:
    if not 1 <= limit <= 20:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 20.")
    profile = _profile_from_upload(resume)
    matcher = _matcher()
    return {
        "category_classifier_prediction": matcher.predict_category(profile["clean_text"]),
        "category_prediction_note": "Broad category prediction only; review the ranked postings for relevance.",
        "matches": matcher.recommend_jobs(profile["clean_text"], limit),
    }


@app.post("/api/skill-gap")
def skill_gap(resume: UploadFile = File(...), role_name: str = Form(...)) -> dict[str, Any]:
    role = _select_role(role_name)
    profile = _profile_from_upload(resume)
    return {
        "job_role": role["job_role"],
        "analysis": analyze_skill_gap(
            profile["skills"],
            role["required_skill_list"],
            role["preferred_skill_list"],
            resume_text=profile["clean_text"],
        ),
    }


@app.post("/api/career-readiness")
def career_readiness(resume: UploadFile = File(...), role_name: str = Form(...)) -> dict[str, Any]:
    role = _select_role(role_name)
    profile = _profile_from_upload(resume)
    return {
        "job_role": role["job_role"],
        "career_readiness": score_career_readiness(
            profile,
            role["required_skill_list"],
            role["preferred_skill_list"],
        ),
    }
