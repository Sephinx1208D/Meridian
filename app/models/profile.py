from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Profile(Base):

    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)

    #Connecting this profile strictly to user id
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    # Personal Academic Details
    gpa = Column(Float, nullable=False)
    ielts_score = Column(Float, nullable=True)
    toefl_score = Column(Integer, nullable=True)
    major_preference = Column(String, nullable=False)

    #Budget & Location Prefernces
    max_tuition_budget = Column(Float, nullable=False)
    preferred_countries = Column(String, nullable=True)  # Comma-separated list e.g., "USA,UK,Germany"
    requires_scholarship = Column(Boolean, default=False)

    # This will be the core input text for the machine learning embedding model 
    # With which it will come up with recommendation
    career_goals_statement = Column(String, nullable=False)

    #Reverse connection back to the user object
    user = relationship("User", back_populates="profile")