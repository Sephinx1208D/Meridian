from sqlalchemy import Column, Integer, String, JSON, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Report(Base):
   
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # State flags: "pending", "processing", "completed", "failed"
    status = Column(String, default="pending", nullable=False)
    
    # Store the actual array of recommended match results directly inside SQL as a JSON block
    recommendations_data = Column(JSON, nullable=True)
    
    # Path where the finalized, compiled PDF is saved on the server/storage
    pdf_file_path = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Connect back to the parent user
    user = relationship("User", back_populates="reports")