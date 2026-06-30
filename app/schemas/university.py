from pydantic import BaseModel
from typing import List, Optional

class UniveristyDirectoryResponse(BaseModel):
    id: int
    name: str
    country: str
    rank: int
    tuition_fee_usd: float
    living_cost_usd: Optional[float] = 12000.0
    scholarships_available: bool

    class Config:
        from_attributes = True


class PaginatedUniversityResponse(BaseModel):
    items: List[UniveristyDirectoryResponse]
    total: int
    page: int
    size: int