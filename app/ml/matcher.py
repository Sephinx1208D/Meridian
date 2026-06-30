from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.university import University
from app.ml.embedder import embedder

def calculate_weighted_score(
        uni: University,
        similarity_score: float,
        student_budget: float,
        student_gpa: float
) -> float:
    # 1. Semantic Similarity Score (0.0 to 1.0)
    sem_score = similarity_score

    # 2. Budget Fit Score (Reward premium but affordable options)
    total_cost = uni.tuition_fee_usd + (uni.living_cost_usd or 12000.0)
    if total_cost <= student_budget:
        # Instead of a flat 1.0, reward schools that actually utilize budget for quality
        budget_score = 1.0 if total_cost > (student_budget * 0.4) else 0.7
    else:
        excess = total_cost - student_budget
        allowed_margin = student_budget * 0.5
        budget_score = max(0.0, 1.0 - (excess / allowed_margin))
    
    # 3. Academic Eligibility Score
    if not uni.min_gpa or student_gpa >= uni.min_gpa:
        academic_score = 1.0
    else:
        academic_score = max(0.0, 1.0 - (uni.min_gpa - student_gpa))

    # 4. Prestige / Global Ranking Score (NEW! Highly scales elite institutions)
    # Rank 1 -> 1.0 score, Rank 1000 -> 0.0 score
    prestige_score = max(0.0, 1.0 - (uni.rank / 1000.0))

    # 5. Scholarship Bonus
    scholarship_bonus = 1.0 if uni.scholarships_available else 0.5

    # Refactored Weights: 30% Semantics, 20% Prestige/Rank, 20% Budget, 20% Eligibility, 10% Scholarship
    final_score = (
        (0.30 * sem_score) +
        (0.20 * prestige_score) +
        (0.20 * budget_score) +
        (0.20 * academic_score) + 
        (0.10 * scholarship_bonus)
    )
    return round(final_score, 4)

def get_educational_recommendations(
        db: Session,
        student_profile: Dict[str, Any],
        limit: int = 10
) -> List[Dict[str, Any]]:
    """ Fetches the top 30 recommendations from the university ingested data and gets weighted scored to fetch the top 10 choices based on personal constraints """

    profile_summary = (
        f"Student profile interested in {student_profile['field_of_study']}. "
        f"Budget: {student_profile['budget']} USD per year. "
        f"Academic scores: GPA {student_profile['gpa']} out of 4.0. "
        f"Career goal: {student_profile['career_goal']}."
    )

    # Keep as a pure numeric list of floats so pgvector handles it natively
    student_vector = embedder.generate_embedding(profile_summary)
    student_vector = [float(x) for x in student_vector]

    # Calculate cosine distance expression directly inside the database query
    distance_expr = University.embedding.cosine_distance(student_vector)

    # Pulling Candidate Pool alongside their specific similarity metric in a single fast query
    raw_candidates = (
        db.query(University, distance_expr)
        .order_by(distance_expr)
        .limit(30)
        .all()
    )

    scored_list = []
    for uni, raw_distance in raw_candidates:
        distance_val = raw_distance if raw_distance is not None else 0.5
        similarity_score = 1.0 - distance_val

        final_score = calculate_weighted_score(
            uni=uni,
            similarity_score=similarity_score,
            student_budget=student_profile['budget'],
            student_gpa=student_profile['gpa']
        )

        scored_list.append({
            "university": uni,  # Fixed spelling typo from "univeristy"
            "final_score": final_score,
            "semantic_similarity": round(similarity_score, 4)
        })

    # Sort candidates by composite multi-criteria weight
    scored_list.sort(key=lambda x: x["final_score"], reverse=True)

    top_picks = []
    for item in scored_list[:limit]:
        uni = item["university"]
        top_picks.append({
            "name": uni.name,
            "country": uni.country,
            "rank": uni.rank,
            "final_match_score": item["final_score"],
            "semantic_similarity": item["semantic_similarity"],
            "tuition_fee_usd": uni.tuition_fee_usd
        })

    return top_picks