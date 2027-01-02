from functools import lru_cache
from pathlib import Path
import tempfile
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from backend.database import get_role_skill_profiles
from features.career_readiness.main import score_career_readiness
from features.resume_analysis.job_matcher import load_model
from features.resume_analysis.resume_parser import parse_resume
from features.skill_gap.main import analyze_skill_gap

router = APIRouter(prefix="/resume", tags=["Resume Intelligence"])
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = (
    PROJECT_ROOT
    / "features"
    / "resume_analysis"
    / "models"
    / "job_postings_matcher.joblib"
)
MAX_RESUME_BYTES = 10 * 1024 * 1024
@lru_cache(maxsize=1)
def _get_job_matcher():
    return load_model(MODEL_PATH)

def _split_skills(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [item.strip() for item in str(value or "").split("|") if item.strip()]

def _find_role(role_rows, requested_role):
    target = requested_role.casefold().strip()
    for row in role_rows:
        if str(row.get("job_role", "")).casefold().strip() == target:
            return row
    examples = [str(row.get("job_role", "")) for row in role_rows[:8]]
    raise HTTPException(
        status_code=404,
        detail=(
            f"Role '{requested_role}' was not found in job_role_skills.csv. "
            f"Examples: {', '.join(examples)}"
        ),
    )

@router.get("/roles")
def list_resume_roles():
    try:
        rows = get_role_skill_profiles()
        roles = sorted(
            {str(row.get("job_role", "")).strip() for row in rows if row.get("job_role")}
        )
        return {"roles": roles}
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.post("/analyze")
async def analyze_uploaded_resume(
    file: UploadFile = File(...),
    role: str | None = Form(default=None),
    job_limit: int = Form(default=5, ge=1, le=20),
):
    """Analyze one PDF and optionally compare it with a selected role."""
    filename = (file.filename or "").lower()
    if not filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF resume.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded PDF is empty.")
    if len(content) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume must be 10 MB or smaller.")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)

        profile = parse_resume(temp_path)
        resume_text = profile.get("clean_text", "")

        public_profile = {
            key: profile.get(key)
            for key in (
                "name",
                "email",
                "phone",
                "education",
                "experience",
                "projects",
                "certifications",
                "skills",
            )
        }

        response = {
            "profile": public_profile,
            "job_matches": [],
            "job_matching_note": None,
            "selected_role": None,
            "skill_gap": None,
            "career_readiness": None,
        }

        try:
            matcher = _get_job_matcher()
            response["predicted_job_category"] = matcher.predict_category(resume_text)
            response["job_matches"] = matcher.recommend_jobs(resume_text, limit=job_limit)
            response["job_matching_note"] = (
                "Postings are ranked by text similarity. The category prediction is a broad label, "
                "not a hiring or suitability decision."
            )
        except (FileNotFoundError, ValueError, RuntimeError) as error:
            response["job_matching_note"] = f"Job matching is unavailable: {error}"

        if role and role.strip():
            role_rows = get_role_skill_profiles()
            selected = _find_role(role_rows, role)
            required = _split_skills(selected.get("required_skills"))
            preferred = _split_skills(selected.get("preferred_skills"))

            gap = analyze_skill_gap(
                profile.get("skills", []),
                required,
                preferred,
                resume_text=resume_text,
            )
            readiness = score_career_readiness(profile, required, preferred)
            response["selected_role"] = selected.get("job_role")
            response["skill_gap"] = gap
            response["career_readiness"] = readiness

        return response
    except HTTPException:
        raise
    except (FileNotFoundError, ValueError, RuntimeError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=500, detail="Resume analysis failed.") from error
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        await file.close()
