from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

from app.models.profile import Profile
from app.models.report import Report

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Account status flag: Set to False on registration until OTP is verified
    is_active = Column(Boolean, default=False)

    # OTP security fields
    otp_code = Column(String, nullable=True)
    otp_expires_at = Column(DateTime, nullable=True)

    # 1. A user can have one detailed academic profile
    profile = relationship("Profile", back_populates="user", uselist=False)

    # 2. A user can generate multiple recommendation reports over time
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")

    