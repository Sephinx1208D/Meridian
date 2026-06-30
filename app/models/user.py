from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 1. Auser can have one detailed acdemic profile
    profile = relationship("Profile", back_population="user", uselist=False, cascade="all, delete-orphan")

    # 2. Auser can geenrate multiple recommendation reports over time
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")

    