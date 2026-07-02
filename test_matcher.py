from app.database import SessionLocal
from app.ml.matcher import get_educational_recommendations

def test_re_ranking():
    db = SessionLocal()
    try:
        mock_student = {
            "field_of_study": "Computer Science",
            "budget": 45000.0,
            "gpa": 3.8,
            "career_goal": "industry-focused software engineering roles",
            "target_countries": ["US", "Canada", "Germany"],  # Added to align with your schema structure
            "scholarship_required": False
        }

        recommendations = get_educational_recommendations(db, mock_student, limit=5)

        # Pytest verification check: Ensure the pipeline returns a valid list layout
        assert isinstance(recommendations, list), "Recommendations should return a list structure"
        
        # If your seed data is populated, verify that it pulled matches correctly
        if len(recommendations) > 0:
            assert "name" in recommendations[0], "Returned item structure must contain a name identifier"
            assert "final_match_score" in recommendations[0], "Returned item must include a calculated final match score"
            assert len(recommendations) <= 5, "The calculation limits must honor the query constraints"

    finally:
        db.close()