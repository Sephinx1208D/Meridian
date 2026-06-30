# test_matcher.py
from app.database import SessionLocal
from app.ml.matcher import get_educational_recommendations

def test_re_ranking():
    db = SessionLocal()
    try:
        mock_student = {
            "field_of_study": "Computer Science",
            "budget": 45000.0,
            "gpa": 3.8,
            "career_goal": "industry-focused software engineering roles"
        }

        print("🤖 Running Meridian Multi-Criteria Matching Engine...")
        recommendations = get_educational_recommendations(db, mock_student, limit=5)

        print(f"\n🎯 Top 5 Best-Fit Picks For Student:")
        print("=" * 60)
        for rank, rec in enumerate(recommendations, 1):
            print(f"{rank}. {rec['name']} ({rec['country']})")
            print(f"   🏆 Final Match Score: {rec['final_match_score']} (Semantic Sim: {rec['semantic_similarity']})")
            print(f"   💸 Tuition Cost: ${rec['tuition_fee_usd']}/year")
            print("-" * 60)

    finally:
        db.close()

if __name__ == "__main__":
    test_re_ranking()