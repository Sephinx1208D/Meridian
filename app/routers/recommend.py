# The following is the backend route for the main input from the user /recommend
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.schemas.student import StudentProfileCreate, RecommendationResponse
from app.database import get_db 
from app.ml.matcher import get_educational_recommendations

router = APIRouter(
    prefix="/api/v1",
    tags=["Recommendations"]
)

@router.post(
    "recommend",
    response_model=List[RecommendationResponse],
    status_code=status.HTTP_200_OK,
    summary="Fetch synchronous university recommendations",
    description="Processes profile text metrics through the Meridian embedding pipeline and executes multi-criteria re-ranking"
)

def recommend_universities(
    profile_data: StudentProfileCreate,
    db: Session = Depends(get_db)
):
    try:

        Student_profile_dict = {
            "field_of_study": profile_data.field_of_study,
            "budget": profile_data.budget,
            "gpa": profile_data.gpa,
            "career_goal": profile_data.career_goal,
            "target_countries":profile_data.target_countries,
            "scholarship_required": profile_data.scholarship_required
        }

        # Invoking the matching calculation engine
        recommendations = get_educational_recommendations(
            db = db,
            student_profile=Student_profile_dict,
            limit=10
        )

        if not recommendations:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No suitable institution matching the core criteria"
            )
        
        return recommendations
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline Procesing Error: {str(e)}"
        )