"""POST / (Trigger): Fetches the logged-in student's active profile details, commits a brand new Report row to the database in a "pending" state, hands the work off to Celery via .delay(), and instantly sends a 202 Accepted back so the UI never blocks.
GET /{report_id} (Polling Hook): Allows Next.js to cleanly check up on the state of that background job."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.user import User
from app.models.profile import Profile
from app.models.report import Report
from app.schemas.report import ReportStatusResponse, ReportDetailResponse
from app.utils.security import get_current_user_email
from app.workers.report_worker import generate_university_report_task

router = APIRouter(prefix="/reports", tags=["Async Reports System"])

@router.post("/", status_code=status.HTTP_202_ACCEPTED, response_model=ReportStatusResponse)
def trigger_report_generation(db: Session = Depends(get_db), current_user_email: str = Depends(get_current_user_email)):
    """
    Kicks off the heavy background recommendation sequence.
    Instantly returns a 202 Accepted status with the Report ID.
    """
    # 1. Fetch authenticated user context
    user = db.query(User).filter(User.email == current_user_email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    # 2. Assert the user has actually completed their onboarding questionnaire profile template
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    if not profile:
        raise HTTPException(
            status_code=400, 
            detail="Onboarding metrics missing. Please save your student profile parameters first."
        )

    # 3. Initialize a pending tracking container in the database
    new_report = Report(
        user_id=user.id,
        status="pending"
    )
    db.add(new_report)
    db.commit()
    db.refresh(new_report)

    # 4. Dispatch the execution load off to the Celery broker asynchronously
    # Passing the report ID and user context so the worker can operate autonomously
    generate_university_report_task.delay(new_report.id, user.email)

    return new_report



@router.get("/{report_id}", response_model=ReportDetailResponse)
def get_report_details(report_id: int, db: Session = Depends(get_db), current_user_email: str = Depends(get_current_user_email)):
    """
    Lightweight endpoint targeted by Next.js pooling hooks.
    Returns status variables or full JSON data blocks upon completion.
    """
    user = db.query(User).filter(User.email == current_user_email).first()
    
    # Locate report row item matching security scope boundaries
    report = db.query(Report).filter(Report.id == report_id, Report.user_id == user.id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Requested report records not found.")

    return report