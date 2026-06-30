from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.university import University
from app.schemas.university import PaginatedUniversityResponse

router = APIRouter(
    prefix="/api/v1",
    tags=["Universities"]
)

@router.get(
    "/universities",
    response_model=PaginatedUniversityResponse,
    summary="Search and filter university database with pagination"
)

def get_universities(
    country: Optional[str] = Query(None,decription="Filter by country name"),
    max_budget: Optional[float] = Query(None,decription="Maximum total tuition fee ceiling"),
    max_rank: Optional[int] = Query(None,description="Filter by maximum global QS rank threshold"),
    page: int = Query(1,ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    
    query = db.query(University)

    if country:
        query = query.filter(University.country.ilike(f"%{country}%"))
    if max_budget:
        query = query.filter(University.tuition_fee_usd <= max_budget)
    if max_rank:
        query = query.filter(University.rank <= max_rank)
    
    #Calculate totals for pagination metadata
    total_count = query.count()

    #Applying offset and limit pagination
    offset = (page - 1) * size
    results = query.order_by(University.rank.asc()).offset(offset).limit(size).all()

    return {
        "items":results,
        "total": total_count,
        "page": page,
        "size": size
    }

