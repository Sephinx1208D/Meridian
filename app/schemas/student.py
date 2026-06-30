from pydantic import BaseModel, Field
from typing import List, Optional,Literal

class StudentProfileCreate(BaseModel):
    field_of_study: str = Field(...,description="Desired discipline, e.g., CS, Engineering, Business", examples=["Computer Science"])
    budget: float = Field(..., description="Annual tuition + living costs in USD", gt=0, examples=[45000.0])
    gpa: float = Field(...,description="Academic GPA normalised to a 4.0 scale", ge=0, le=4.0, examples=[3.7])
    career_goal: Literal["research-focused", "industry-focused"] = Field(...,description="Primary professional Trajectory", examples=["industry-focused"])
    
    # Optimal paramter placeholder for future pipleine filtering
    target_countries: Optional[List[str]] = Field(default_factory=list, examples=[["US","Canada","Germany"]])
    scholarship_required: bool = Field(default=False)

class RecommendationResponse(BaseModel):
    name: str
    country : str
    rank : int
    final_match_score : float
    semantic_similarity : float
    tuition_fee_usd : float

    class Config:
        from_attributes = True