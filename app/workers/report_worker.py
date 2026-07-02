from celery import Celery
from app.config import settings
from app.database import SessionLocal
from app.models.user import User
from app.models.profile import Profile
from app.models.report import Report

# Core pipeline imports
from app.ml.matcher import get_educational_recommendations  
from app.utils.llm import generate_recommendation_narrative  
from app.utils.pdf import generate_report_pdf  # Import our ReportLab compilation engine

celery_app = Celery(
    "Meridian_workers",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

@celery_app.task(name="tasks.generate_university_report")
def generate_university_report_task(report_id: int, user_email: str):
    """
    Asynchronous Core Task Pipeline:
    1. Grabs a fresh DB session and switches status to 'processing'.
    2. Maps DB Profile data into the exact schema your ML matcher expects.
    3. Runs the vector search + weighted scorer.
    4. Loops through matches to append OpenRouter AI narratives.
    5. Generates a pristine, styled downloadable PDF artifact asset.
    6. Saves the file path string and updates status to 'completed'.
    """
    print(f"[Worker] Picking up processing job for Report ID: {report_id}")
    
    db = SessionLocal()
    try:
        # 1. Fetch current tracking record
        report = db.query(Report).filter(Report.id == report_id).first()
        if not report:
            print(f"[Worker] Report {report_id} not found in database.")
            return

        # 2. Transition state to 'processing'
        report.status = "processing"
        db.commit()

        # 3. Gather user profile data metrics
        user = db.query(User).filter(User.email == user_email).first()
        profile = db.query(Profile).filter(Profile.user_id == user.id).first()

        if not profile:
            report.status = "failed"
            db.commit()
            print(f"[Worker] Profile parameters missing for user {user_email}.")
            return

        print(f"[Worker] Formatting parameters for ML Recommender Engine...")
        student_profile_payload = {
            "field_of_study": profile.major_preference,
            "budget": profile.max_tuition_budget,
            "gpa": profile.gpa,
            "career_goal": profile.career_goals_statement
        }

        # 4. Invoke your real ML matching script
        top_10_recommendations = get_educational_recommendations(
            db=db,
            student_profile=student_profile_payload,
            limit=10
        )

        print(f"[Worker] Generating advisor insights via OpenRouter fallback array...")
        enriched_recommendations = []
        
        # 5. Intercept the list and generate custom reasoning for each school
        for index, uni in enumerate(top_10_recommendations):
            print(f"   ↳ [LLM Engine] Customizing narrative for #{index + 1}: {uni['name']}")
            ai_justification = generate_recommendation_narrative(
                student_profile=student_profile_payload,
                university=uni
            )
            uni["advisor_rationale"] = ai_justification
            enriched_recommendations.append(uni)

        # Update matching payload in database memory frame
        report.recommendations_data = enriched_recommendations
        db.commit()

        print(f"[Worker] Compiling premium ReportLab PDF document layout...")
        # 6. Build the physical PDF asset on disk
        generated_pdf_file_path = generate_report_pdf(
            report_id=report.id,
            student_profile=student_profile_payload,
            recommendations=enriched_recommendations
        )

        # Assuming your Report model has a column named pdf_url or report_path to store the static location:
        # If your column has a slightly different name, match it right here (e.g., report.pdf_path)
        if hasattr(report, 'pdf_url'):
            report.pdf_url = f"/static/reports/{generated_pdf_file_path.split('/')[-1]}"
        
        # 7. For this milestone, we flip the state to completed!
        report.status = "completed"
        db.commit()
        print(f"[Worker] Successfully calculated recommendations and drew PDF for Report ID: {report_id}")

    except Exception as e:
        db.rollback()
        report = db.query(Report).filter(Report.id == report_id).first()
        if report:
            report.status = "failed"
            db.commit()
        print(f"[Worker] Critical processing failure on Report Task {report_id}: {str(e)}")
        
    finally:
        db.close()  # Clean up database connection instances