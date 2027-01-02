import pandas as pd
from fastapi import APIRouter, HTTPException
from backend.database import get_companies, get_job_postings
from backend.schemas.recommendation import RecommendationRequest
from features.recommendation.recommendation import (
    recommend_companies,
    recommend_job_roles,
)
from features.recommendation.user_profile import UserProfile

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])
def create_profile(data):
    return UserProfile(
        skills=data.skills,
        work_life_balance=data.work_life_balance,
        culture_values=data.culture_values,
        career_opp=data.career_opp,
        comp_benefits=data.comp_benefits,
    )
@router.post("/companies")
def company_recommendations(data: RecommendationRequest):
    try:
        profile = create_profile(data)
        frame = pd.DataFrame(get_companies())
        if frame.empty:
            return {"recommendations": []}
        results = recommend_companies(frame, profile, top_n=data.top_n)
        return {"recommendations": results.to_dict(orient="records")}
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

@router.post("/job-roles")
def job_role_recommendations(data: RecommendationRequest):
    """Recommend individual postings from all_job_post.csv, not role profiles."""
    try:
        profile = create_profile(data)
        frame = pd.DataFrame(get_job_postings())
        if frame.empty:
            return {"recommendations": []}
        results = recommend_job_roles(frame, profile, top_n=data.top_n)
        return {"recommendations": results.to_dict(orient="records")}
    except Exception as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
