from pydantic import BaseModel, Field

class RecommendationRequest(BaseModel):
    skills: str = ""
    work_life_balance: float = Field(default=70, ge=0, le=100)
    culture_values: float = Field(default=70, ge=0, le=100)
    career_opp: float = Field(default=70, ge=0, le=100)
    comp_benefits: float = Field(default=70, ge=0, le=100)
    top_n: int = Field(default=5, ge=1, le=20)
