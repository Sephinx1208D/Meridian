from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any

class ReportStatusResponse(BaseModel):
    id: int
    user_id: int
    status: str  # "pending", "processing", "completed", "failed"
    created_at: datetime

    class Config:
        from_attributes = True

class ReportDetailResponse(BaseModel):
    id: int
    user_id: int
    status: str
    recommendations_data: Optional[List[Dict[str, Any]]] = None  # Holds the top 10 matched university json objects
    pdf_file_path: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True