from sqlalchemy import Column, Integer, String, Float, JSON, Boolean
from pgvector.sqlalchemy import Vector
from app.database import Base

class University(Base):

    __tablename__ = "universities"

    # 1. Primary Key Identifier
    id = Column(Integer,primary_key=True, index=True)

    # 2. Basic Relational Metadata
    name = Column(String, nullable=False, index=True)
    country = Column(String, nullable=False, index=True)
    rank = Column(Integer,nullable=False)

    # 3. Financial & Academic Boundaries (Used for Stage 1 Hard Filtering)
    tuition_fee_usd = Column(Float,nullable=False)
    living_cost_usd = Column(Float,nullable=True)
    min_gpa = Column(Float,nullable=True)
    min_ielts = Column(Integer, nullable=True)
    min_toefl = Column(Integer, nullable=True)

    # 4. Contextual & Course Unstructured Data
    courses_offered = Column(JSON, nullable=True) #It will be stored as array of objects like mongoDB
    scholarships_available = Column(Boolean,default=False)

    # 5.This is the machine learning layer
    # When the user inputs data and the following is passed to the embedding model [all-MiniLM-L6-v2]
    # which converts it into 384 dimensions which will then undergo cosine similarity with the data present in the pgvector database

    embedding = Column(Vector(384), nullable=True)
